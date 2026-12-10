# NovaCart on Kubernetes (optional)

The primary deployment target for this project is a single AWS EC2 instance
running Docker Compose (see `docs/AWS_DEPLOYMENT.md`). These manifests are kept
for clusters (EKS, k3s, minikube...) and are a complete, working baseline.

## What is included

| File | Resources |
| --- | --- |
| `00-namespace.yaml` | `novacart` namespace |
| `01-config.yaml` | ConfigMap (non-secret settings) |
| `secret.example.yaml` | Secret template (applied manually, not by kustomize) |
| `02-postgres.yaml` | PostgreSQL 16 StatefulSet, headless Service, 10Gi PVC |
| `03-backend.yaml` | Backend Deployment (2 replicas) + Service + media PVC |
| `04-frontend.yaml` | Nginx ConfigMap, Frontend Deployment + LoadBalancer Service |
| `05-ingress.yaml` | Optional Ingress (disabled by default) |

Media uploads are stored on a `ReadWriteOnce` PVC and served by Django
(`SERVE_MEDIA=true`). For multi-node clusters use an RWX volume (EFS/NFS) or
object storage (S3) instead.

## Deploy

```bash
# 1. Create the real secret (do not commit credentials)
kubectl create namespace novacart --dry-run=client -o yaml | kubectl apply -f -
kubectl -n novacart create secret generic novacart-secrets \
  --from-literal=SECRET_KEY="$(python -c 'import secrets;print(secrets.token_urlsafe(50))')" \
  --from-literal=DB_PASSWORD='strong-password' \
  --from-literal=POSTGRES_PASSWORD='strong-password' \
  --dry-run=client -o yaml | kubectl apply -f -

# 2. Apply everything
kubectl apply -k infrastructure/k8s

# 3. Point services at a specific image tag
kubectl -n novacart set image deployment/novacart-backend \
  backend=mostafaelshplangy/novacart-backend:sha-<git-sha>
kubectl -n novacart set image deployment/novacart-frontend \
  frontend=mostafaelshplangy/novacart-frontend:sha-<git-sha>

# 4. Watch the rollout
kubectl -n novacart rollout status deployment/novacart-backend
kubectl -n novacart rollout status deployment/novacart-frontend
```

The frontend `LoadBalancer` Service exposes the app; on EKS this provisions an
AWS ELB/CLB. Set `ALLOWED_HOSTS` / `CORS_ALLOWED_ORIGINS` in the ConfigMap to
the load balancer DNS name once it is known.

## Notes

- `01-config.yaml` contains only non-secret configuration. Create the Secret
  with `kubectl` as shown above; `secret.example.yaml` documents its shape and
  is intentionally **not** part of `kustomization.yaml`.
- Migrations run automatically from the backend entrypoint
  (`RUN_MIGRATIONS=true`).
- Two backend replicas run `collectstatic` at build time and serve static files
  with WhiteNoise, so no separate static volume is required.
