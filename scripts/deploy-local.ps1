# Deploys the image built by the pipeline to the local Docker Desktop Kubernetes.
# Usage:  .\scripts\deploy-local.ps1 -Owner your-github-name-in-lowercase
param(
    [Parameter(Mandatory = $true)][string]$Owner,
    [string]$Sha = (git rev-parse HEAD)
)

$image = "ghcr.io/$Owner/devops-mini:$Sha"
Write-Host "Deploying $image"

kubectl apply -f k8s/00-namespaces.yaml
(Get-Content k8s/app/deployment.yaml) -replace 'IMAGE_PLACEHOLDER', $image | kubectl apply -f -
kubectl apply -f k8s/app/service.yaml
kubectl rollout status deployment/flask-app -n devops-app --timeout=180s
kubectl get pods,svc -n devops-app