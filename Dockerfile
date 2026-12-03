# ---- base: runtime dependencies and app code ----
FROM python:3.11-slim AS base
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .

# ---- test: the build fails here if a test fails ----
FROM base AS test
COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt
COPY tests/ tests/
RUN python -m pytest -q

# ---- final: the image that is deployed (last stage = default) ----
FROM base AS final
ARG APP_VERSION=v1
ARG GIT_SHA=local
ENV APP_VERSION=$APP_VERSION \
    GIT_SHA=$GIT_SHA
EXPOSE 5000
CMD ["python", "app.py"]