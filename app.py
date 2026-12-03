import os
import random
import socket
import time

from flask import Flask, Response, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest

app = Flask(__name__)

VERSION = os.environ.get("APP_VERSION", "v1")
GIT_SHA = os.environ.get("GIT_SHA", "local")

REQUESTS = Counter(
    "http_requests_total", "Total HTTP requests", ["method", "endpoint", "status"]
)
LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["endpoint"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5),
)
IN_PROGRESS = Gauge("http_requests_in_progress", "Requests being handled right now")
APP_INFO = Gauge("app_info", "Which version is running", ["version"])
APP_INFO.labels(GIT_SHA[:7]).set(1)

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DevOps mini project</title>
<style>
body { margin: 0; min-height: 100vh; display: grid; place-items: center;
       font-family: "Segoe UI", Arial, sans-serif; background: #0f172a; color: #e2e8f0; }
.card { background: #1e293b; padding: 32px 40px; border-radius: 14px;
        max-width: 540px; box-shadow: 0 10px 30px rgba(0, 0, 0, .4); }
h1 { margin: 0 0 6px; font-size: 1.6rem; }
p { margin: 4px 0; color: #94a3b8; }
.row { margin-top: 18px; display: grid; grid-template-columns: auto 1fr; gap: 6px 16px; }
.k { color: #38bdf8; font-weight: 600; }
</style>
</head>
<body>
<div class="card">
<h1>Observable app, shipped by a pipeline</h1>
<p>CI/CD builds it, Kubernetes runs it, Prometheus watches it.</p>
<div class="row">
<span class="k">Version</span><span>__VERSION__</span>
<span class="k">Commit</span><span>__SHA__</span>
<span class="k">Pod</span><span>__HOST__</span>
</div>
</div>
</body>
</html>"""

@app.before_request
def start_timer():
    if request.path == "/metrics":
        return
    request.start_time = time.time()
    IN_PROGRESS.inc()

@app.after_request
def record_metrics(response):
    if request.path == "/metrics":
        return response
    endpoint = request.url_rule.rule if request.url_rule else "unmatched"
    REQUESTS.labels(request.method, endpoint, str(response.status_code)).inc()
    LATENCY.labels(endpoint).observe(time.time() - request.start_time)
    IN_PROGRESS.dec()
    return response

@app.route("/")
def home():
    time.sleep(random.uniform(0.01, 0.08))
    return (PAGE.replace("__VERSION__", VERSION)
                .replace("__SHA__", GIT_SHA[:7])
                .replace("__HOST__", socket.gethostname()))

@app.route("/health")
def health():
    return "OK", 200

@app.route("/slow")
def slow():
    time.sleep(random.uniform(0.8, 1.5))
    return "That was slow\n"

@app.route("/error")
def error():
    return "Something broke\n", 500

@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)