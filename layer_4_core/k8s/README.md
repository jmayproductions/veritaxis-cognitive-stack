# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Kubernetes Deployment Guide
# ═══════════════════════════════════════════════════════════════════════════════

# Prerequisites
Before deploying to Kubernetes, ensure you have:
- kubectl installed and configured
- A Kubernetes cluster (GKE, EKS, AKS, or local)
- Container registry access (Docker Hub, GCR, ECR, etc.)
- Ingress controller (nginx-ingress recommended)
- cert-manager for TLS (optional but recommended)

# Quick Start

## 1. Build and Push Docker Image

```bash
# Build the image
docker build -t your-registry/s-tier-llm-core:latest .

# Push to registry
docker push your-registry/s-tier-llm-core:latest

# Update k8s/deployment.yaml with your image name
```

## 2. Create Namespace

```bash
kubectl apply -f k8s/namespace.yaml
```

## 3. Create Secrets

**IMPORTANT**: Never commit secrets to version control!

```bash
# Create secrets from command line
kubectl create secret generic stier-secrets \
  --from-literal=openai-api-key=sk-your-key-here \
  --from-literal=anthropic-api-key=sk-ant-your-key-here \
  --from-literal=postgres-password=your-secure-password \
  --from-literal=redis-password=your-secure-password \
  --from-literal=jwt-secret=your-jwt-secret-min-32-chars \
  --from-literal=api-key=your-api-key \
  -n s-tier-llm

# Verify secret creation
kubectl get secrets -n s-tier-llm
```

## 4. Create ConfigMap

```bash
kubectl apply -f k8s/configmap.yaml
```

## 5. Deploy Database Layer

```bash
# Deploy Redis
kubectl apply -f k8s/redis.yaml

# Deploy PostgreSQL
kubectl apply -f k8s/postgres.yaml

# Wait for databases to be ready
kubectl wait --for=condition=ready pod -l app=redis -n s-tier-llm --timeout=120s
kubectl wait --for=condition=ready pod -l app=postgres -n s-tier-llm --timeout=120s
```

## 6. Deploy API

```bash
# Create PVC for data
kubectl apply -f k8s/pvc.yaml

# Deploy API
kubectl apply -f k8s/deployment.yaml

# Wait for deployment
kubectl wait --for=condition=available deployment/stier-api -n s-tier-llm --timeout=300s
```

## 7. Configure Ingress (Optional)

```bash
# Install nginx-ingress controller if not already installed
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.8.1/deploy/static/provider/cloud/deploy.yaml

# Update k8s/ingress.yaml with your domain
# Then apply:
kubectl apply -f k8s/ingress.yaml
```

# Verification

## Check All Resources

```bash
# List all resources
kubectl get all -n s-tier-llm

# Check pod status
kubectl get pods -n s-tier-llm

# View logs
kubectl logs -f deployment/stier-api -n s-tier-llm

# Check services
kubectl get svc -n s-tier-llm
```

## Test API

```bash
# Port forward for local testing
kubectl port-forward svc/stier-api-service 8000:8000 -n s-tier-llm

# Test health endpoint
curl http://localhost:8000/health

# Test chat endpoint
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

# Scaling

## Manual Scaling

```bash
# Scale API pods
kubectl scale deployment stier-api --replicas=5 -n s-tier-llm
```

## Auto-scaling

The HPA is already configured in deployment.yaml and will automatically scale based on CPU/memory usage (3-10 replicas).

```bash
# Check HPA status
kubectl get hpa -n s-tier-llm

# Describe HPA
kubectl describe hpa stier-api-hpa -n s-tier-llm
```

# Monitoring

## View Logs

```bash
# Follow API logs
kubectl logs -f -l app=stier-api -n s-tier-llm

# View Redis logs
kubectl logs -f -l app=redis -n s-tier-llm

# View PostgreSQL logs
kubectl logs -f -l app=postgres -n s-tier-llm
```

## Metrics

```bash
# Get pod metrics
kubectl top pods -n s-tier-llm

# Get node metrics
kubectl top nodes
```

# Troubleshooting

## Pod Not Starting

```bash
# Describe pod to see events
kubectl describe pod <pod-name> -n s-tier-llm

# Check logs
kubectl logs <pod-name> -n s-tier-llm --previous

# Check secrets and configmaps
kubectl get secrets -n s-tier-llm
kubectl get configmaps -n s-tier-llm
```

## Database Connection Issues

```bash
# Exec into API pod
kubectl exec -it <api-pod-name> -n s-tier-llm -- /bin/bash

# Test Redis connection
redis-cli -h redis-service -a $REDIS_PASSWORD ping

# Test PostgreSQL connection
PGPASSWORD=$POSTGRES_PASSWORD psql -h postgres-service -U stier -d stier_llm -c '\l'
```

## Resource Issues

```bash
# Check resource usage
kubectl top pods -n s-tier-llm

# Increase resources in deployment.yaml if needed
```

# Updates and Rollbacks

## Rolling Update

```bash
# Update image
kubectl set image deployment/stier-api api=your-registry/s-tier-llm-core:v2 -n s-tier-llm

# Check rollout status
kubectl rollout status deployment/stier-api -n s-tier-llm

# View rollout history
kubectl rollout history deployment/stier-api -n s-tier-llm
```

## Rollback

```bash
# Rollback to previous version
kubectl rollout undo deployment/stier-api -n s-tier-llm

# Rollback to specific revision
kubectl rollout undo deployment/stier-api --to-revision=2 -n s-tier-llm
```

# Cleanup

```bash
# Delete all resources
kubectl delete namespace s-tier-llm

# Or delete individual resources
kubectl delete -f k8s/deployment.yaml
kubectl delete -f k8s/redis.yaml
kubectl delete -f k8s/postgres.yaml
kubectl delete -f k8s/ingress.yaml
kubectl delete -f k8s/pvc.yaml
kubectl delete -f k8s/configmap.yaml
kubectl delete secret stier-secrets -n s-tier-llm
kubectl delete -f k8s/namespace.yaml
```

# Production Recommendations

1. **Use external managed databases** (Cloud SQL, RDS, Azure Database) instead of in-cluster databases
2. **Enable TLS** with cert-manager and Let's Encrypt
3. **Configure backup** for PostgreSQL data
4. **Set resource quotas** at namespace level
5. **Enable Pod Security Standards** (PSS)
6. **Use NetworkPolicies** to restrict traffic between pods
7. **Enable audit logging** for API access
8. **Configure monitoring** with Prometheus and Grafana
9. **Set up alerting** for critical issues
10. **Use secrets management** (Sealed Secrets, External Secrets, Vault)

# Advanced Configuration

## Using External Databases

Edit configmap.yaml to point to external services:
```yaml
REDIS_HOST: "redis.example.com"
POSTGRES_HOST: "postgres.example.com"
```

## Custom Resource Limits

Adjust in deployment.yaml:
```yaml
resources:
  requests:
    memory: "1Gi"
    cpu: "500m"
  limits:
    memory: "4Gi"
    cpu: "2000m"
```

## Multiple Environments

Create separate namespaces for dev/staging/prod:
```bash
kubectl create namespace s-tier-llm-dev
kubectl create namespace s-tier-llm-staging
kubectl create namespace s-tier-llm-prod
```

# Support

For issues or questions:
- GitHub Issues: https://github.com/s-tier-llm-core/s-tier-llm-core/issues
- Documentation: https://s-tier-llm-core.readthedocs.io
