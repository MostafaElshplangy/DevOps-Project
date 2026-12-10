# NovaCart

Full-stack e-commerce demo: **Django REST Framework** API, **Angular 14** storefront,
**PostgreSQL**, containerised with **Docker**, deployed to **AWS EC2** with
**Docker Compose**, and shipped through **GitHub Actions** to **Docker Hub**.
Ansible playbooks and (optional) Kubernetes manifests are included.

---

## Stack

| Layer | Technology |
| --- | --- |
| Backend | Python 3.12, Django 4.2, Django REST Framework, SimpleJWT, WhiteNoise, Gunicorn |
| Frontend | Angular 14 (TypeScript), Nginx |
| Database | PostgreSQL 16 |
| Containers | Docker multi-stage builds + Docker Compose v2 |
| CI/CD | GitHub Actions → Docker Hub → SSH deploy to EC2 |
| Config mgmt | Ansible (Docker CE install, .env rendering, Compose deployment) |
| Optional | Kubernetes manifests (kustomize) |

## Architecture

```
                        ┌──────────────────────────────────────────┐
   Browser  ──HTTP──▶   │  frontend (Nginx :80)                    │
                        │   /            → Angular SPA             │
                        │   /api/, /static/ → backend:8000         │
                        │   /media/     → shared media volume      │
                        └───────────────┬──────────────────────────┘
                                        │
                        ┌───────────────▼──────────────────────────┐
                        │  backend (Gunicorn :8000)                │
                        │  Django + DRF + WhiteNoise               │
                        │  /api/health/  → liveness probe          │
                        └───────────────┬──────────────────────────┘
                                        │
                        ┌───────────────▼──────────────────────────┐
                        │  db (PostgreSQL 16) + named volume       │
                        └──────────────────────────────────────────┘
```

## DevOps team handover

For a tool-by-tool explanation of the project, including the Ansible playbook sequence, Docker/Compose architecture, AWS EC2/SSH setup, GitHub Actions CI/CD workflows, database/media handling, optional Kubernetes/monitoring components, troubleshooting, and team ownership, see **[DevOps Tooling & Team Handover Guide](docs/DEVOPS_TOOLING_GUIDE.md)**.

## DevOps team handover

- **[DevOps Tooling & Team Handover Guide](docs/DEVOPS_TOOLING_GUIDE.md):** explains what each tool does, where its configuration lives, and how the project workflows fit together.
- **[Code Walkthrough — شرح الكود ببساطة](docs/CODE_WALKTHROUGH.md):** explains the actual Dockerfiles, Compose files, GitHub Actions, Ansible playbooks, database schema, and deployment flow with annotated snippets, practical commands, and short presentation answers.

## Repository layout

```
backend/                 Django project (config/) + apps/ (users, products, cart, orders, ...)
frontend/                Angular app, Nginx config, Dockerfile
infrastructure/
  docker-compose.yml     Production stack (EC2)
  docker-compose.dev.yml Local dev stack
  .env.example           Production environment template
  k8s/                   Optional Kubernetes manifests
  monitoring-demo/       Optional Prometheus/Grafana demo
ansible/                 Playbooks, roles, inventories (local + AWS example)
docs/AWS_DEPLOYMENT.md   Step-by-step EC2 deployment guide
.github/workflows/       ci.yml (tests/builds) + deploy.yml (push + SSH deploy)
```

## Quick start (local, Docker)

```bash
cp infrastructure/.env.example infrastructure/.env
# edit SECRET_KEY and POSTGRES_PASSWORD in infrastructure/.env
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml up -d --build
# open http://localhost/
```

Or run the hot-reload development stack (Django runserver + `ng serve`):

```bash
docker compose -f infrastructure/docker-compose.dev.yml up --build
# frontend http://localhost:4200 · backend http://localhost:8000
```

### Without Docker

```bash
# Backend (Python 3.11/3.12)
cd backend
python -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver

# Frontend (Node 20)
cd frontend
npm ci
npm start            # proxies /api to http://localhost:8000
```

## Environment configuration

All runtime configuration is environment driven (see `backend/config/settings.py`).
The production template is [`infrastructure/.env.example`](infrastructure/.env.example);
the backend-only template is [`backend/.env.example`](backend/.env.example).

Key variables:

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Django signing key (required in production) |
| `DEBUG` | `False` in production |
| `ALLOWED_HOSTS` | Comma-separated hosts/IPs |
| `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`, `FRONTEND_URL` | Browser origins |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Database credentials |
| `HTTP_PORT` | Public port (80 = plain HTTP) |
| `IMAGE_TAG` | Docker image tag to deploy (set by CI) |
| `USE_HTTPS` | Enable secure cookies/HSTS/SSL redirect once TLS exists |
| `RUN_MIGRATIONS` | Run `manage.py migrate` on container start |

## Database migrations

Migrations are applied automatically by `backend/entrypoint.sh` on container start.
To run them manually:

```bash
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml \
  exec -T backend python manage.py migrate
```

## Tests and checks

```bash
cd backend
pip install -r requirements-dev.txt
python manage.py check
python -m pytest -q                       # 95 tests

cd ../frontend
npm ci
npm run build -- --configuration production
```

## CI/CD

| Workflow | Trigger | What it does |
| --- | --- | --- |
| [`ci.yml`](.github/workflows/ci.yml) | push/PR to `main` | Django checks + migrations check + pytest, Angular production build, Docker image build (no push) |
| [`deploy.yml`](.github/workflows/deploy.yml) | push to `main` / manual | re-runs tests, builds and pushes images tagged `sha-<commit>` and `latest`, SSHes into EC2 and rolls the Compose stack |

Required repository secrets:

| Secret | Description |
| --- | --- |
| `DOCKER_USERNAME` | Docker Hub user (`mostafaelshplangy`) |
| `DOCKER_PASSWORD` | Docker Hub access token |
| `EC2_HOST` | Public IP / DNS name of the instance |
| `EC2_USER` | SSH user (`ubuntu`) |
| `EC2_SSH_KEY` | Private key (PEM) content |
| `EC2_PORT` | Optional, defaults to 22 |
| `DEPLOY_PATH` | Optional, defaults to `/opt/novacart` |

See [`docs/AWS_DEPLOYMENT.md`](docs/AWS_DEPLOYMENT.md) for the full walkthrough.

## Health endpoints

| Endpoint | Served by | Purpose |
| --- | --- | --- |
| `GET /api/health/` | Django | DB connectivity + version (200/503) |
| `GET /healthz` | Nginx | Frontend container liveness |

Both are used by Docker healthchecks, Compose, Ansible and the deploy workflow.

## Admin

| URL | What |
| --- | --- |
| `/django-admin/` | Django admin (superuser, proxied to the backend) |
| `/admin/` | Angular admin panel (users, products, categories, orders) |

The Angular panel uses the JWT API and the same admin account. Create the first
superuser with:

```bash
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml \
  exec -T backend python manage.py createsuperuser
```

## Security notes

- No credentials are committed; `.env` files are gitignored.
- Django security headers, clickjacking protection, and HSTS/secure cookies when
  `USE_HTTPS=true`.
- The backend runs as a non-root user inside a slim image.
- The backend port is not published to the host; only Nginx on the Compose
  network can reach Gunicorn (which trusts `X-Forwarded-*` from that network).
- Nginx limits request bodies to 25 MB (product image uploads) and adds
  `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` and
  `Permissions-Policy` headers.
- Plain HTTP is the default for the current EC2 deployment; the code is ready
  for TLS (certificate + `USE_HTTPS=true`).

## Demo data (30 products, 5 categories and bundled images)

```bash
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml \
  exec -T backend python /app/seed_products.py
```

The Ansible deploy role does this automatically (`novacart_seed_demo_data=true`).

## Kubernetes (optional)

The Compose deployment is the supported production path. For clusters see
[`infrastructure/k8s/README.md`](infrastructure/k8s/README.md).
