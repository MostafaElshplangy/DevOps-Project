# NovaCart DevOps Tooling & Team Handover Guide

> Purpose: explain the DevOps tools in this repository, where their configuration lives, what each one does, how the pieces work together, and what a teammate can safely demonstrate.
>
> **Important status rule:** this guide distinguishes (1) configuration that exists in Git, (2) workflow steps that are defined to run automatically, and (3) actions confirmed by deployment logs or server output. A file existing in the repository is not proof that its playbook or optional platform was executed on production.

## 1. Project timeline and deployment architecture

NovaCart began as a Django REST Framework + Angular + PostgreSQL application deployed to one AWS EC2 Ubuntu host using Docker Compose. The repository also contains Ansible automation and an optional Kubernetes baseline.

A second storefront was then added under `nextjs-storefront/` using Next.js, Prisma and PostgreSQL. The Next.js deployment workflow was designed to take over the public HTTP port after a private smoke test. The legacy Django/Angular workflow was changed to manual-only, so it remains available as a controlled fallback rather than automatically replacing the newer storefront on every push.

### Current repository architecture

```text
GitHub repository (main)
  |
  +-- backend/                 Django REST API (legacy application)
  +-- frontend/                Angular SPA + Nginx (legacy application)
  +-- infrastructure/          Docker Compose, environment template,
  |                             optional Kubernetes and monitoring examples
  +-- ansible/                 server configuration and deployment automation
  +-- nextjs-storefront/        Next.js storefront + Prisma + PostgreSQL
  +-- .github/workflows/        CI and deployment automation
  |
  +-- AWS EC2 / Ubuntu
        |
        +-- Docker Engine
        +-- Docker Compose
        +-- PostgreSQL container + persistent named volume
        +-- Application container(s)
        +-- HTTP entry point on port 80
```

### Legacy vs current application

| Area | Legacy stack | New storefront |
|---|---|---|
| Frontend | Angular 14 | Next.js App Router |
| Backend | Django + DRF + Gunicorn | Next.js server-side routes/actions |
| Database access | Django ORM | Prisma |
| Database | PostgreSQL 16 | PostgreSQL 16 |
| Web entry point | Nginx container | Next.js container published on host port 80 |
| Compose file | `infrastructure/docker-compose.yml` | `nextjs-storefront/docker-compose.yml` |
| CI | `.github/workflows/ci.yml` | `.github/workflows/deploy-nextjs.yml` verify job; `nextjs-ci.yml` is also present for its configured branch/PR triggers |
| Deployment | `.github/workflows/deploy.yml` (manual only) | `.github/workflows/deploy-nextjs.yml` |

The new workflow's deploy script uses `~/DevOps-Project` on EC2 and a protected environment file at `~/.novacart-nextjs.env`. It does not use the legacy Ansible deployment path.

## 2. AWS EC2 and Ubuntu — hosting layer

**What it is:** AWS EC2 provides the virtual machine. Ubuntu is the operating system on that VM.

**What we did / configured:**
1. Used an EC2 Ubuntu host for the application.
2. Connected to the machine over SSH using the EC2 account/key.
3. Checked host resources and the installed runtime. The host inspection recorded Ubuntu, 2 vCPU, about 3.8 GiB RAM, and Docker/Compose installed.
4. Kept application services inside Docker rather than installing each application runtime directly on Ubuntu.
5. Used the repository checkout at `~/DevOps-Project` for the current Next.js deployment workflow.

**Where to look:** `docs/AWS_DEPLOYMENT.md`, `ansible/inventories/aws/hosts.ini.example`, and `.github/workflows/deploy-nextjs.yml`.

**How to explain it:** “EC2 is the cloud server; Ubuntu is its OS. We administer it through SSH, and Docker Compose runs the application services on it.”

**Operational checks:**
```bash
uname -a
lsb_release -a
free -h
df -h
docker --version
docker compose version
docker ps
```

The public IP shown in an old deployment configuration is an implementation value, not a permanent domain. Confirm the current DNS and TLS setup independently before claiming HTTPS.

## 3. SSH — secure remote administration

**Purpose:** create an encrypted administrative connection from an operator or GitHub Actions runner to EC2.

**How it is used:**
1. A human can connect with the EC2 private key:
   ```bash
   chmod 400 ~/.ssh/novacart-ec2.pem
   ssh -i ~/.ssh/novacart-ec2.pem ubuntu@<EC2_PUBLIC_IP>
   ```
2. GitHub Actions uses the `appleboy/ssh-action` step to connect to the host for automated deployment.
3. The private key is stored as the GitHub Actions secret `EC2_SSH_KEY`, not in the repository.
4. The host, SSH username and optional port are supplied through `EC2_HOST`, `EC2_USER` and `EC2_PORT`.

**Where to look:** `.github/workflows/deploy.yml` and `.github/workflows/deploy-nextjs.yml`; the Ansible AWS inventory example.

**Security:** never commit a PEM key, paste it into source files, print it in workflow logs, or expose it in a screenshot. Limit SSH ingress in the EC2 security group to trusted source addresses where practical.

## 4. Ansible — configuration management and legacy deployment automation

**Purpose:** Ansible automates repeatable server preparation and deployment over SSH. It is agentless: the control machine runs Ansible and connects to the target host using SSH; the target does not need a permanent Ansible agent.

**Important distinction:** the Ansible implementation is present in this repository. The current Next.js production workflow does not call Ansible; it deploys with a GitHub Actions SSH script and Docker Compose. Treat Ansible as the repository's legacy-stack automation path unless a run log for a particular server confirms it was used for that deployment.

### Ansible project structure

| Path | Responsibility |
|---|---|
| `ansible/ansible.cfg` | Default inventory, role lookup and Python interpreter behavior |
| `ansible/inventories/local/hosts.ini` | Local/VM inventory |
| `ansible/inventories/aws/hosts.ini.example` | Example EC2 inventory; copy and fill in host/key locally |
| `ansible/group_vars/all.yml` | Shared defaults: repo path/ref, image names, ports, DB settings, URLs and feature flags |
| `ansible/playbooks/site.yml` | Main orchestration playbook |
| `ansible/roles/common/tasks/main.yml` | Basic Ubuntu packages |
| `ansible/roles/docker/tasks/main.yml` | Official Docker repository, Docker Engine, Compose and Buildx |
| `ansible/roles/deploy/defaults/main.yml` | Shared Docker Compose command |
| `ansible/roles/deploy/tasks/main.yml` | Validate/pull/build/start stack and health checks |
| `ansible/roles/deploy/tasks/media.yml` | Prepare media directory, copy missing product images and seed catalog |
| `ansible/templates/env.j2` | Generate the legacy production environment file |
| `ansible/roles/deploy/files/product-images/` | Bundled sample product images |
| `ansible/roles/deploy/files/seed_novacart.py` | Seed helper retained in the Ansible role |

### What the Ansible playbook does — in execution order

The entry point is `ansible/playbooks/site.yml`.

1. **Connect and gather facts.** It targets the inventory group/hosts, enables privilege escalation with `become: true`, and gathers Ubuntu facts. These facts are later used to choose the correct Docker repository distribution codename and host values.
2. **Prepare the OS.** The `common` role updates the APT cache and installs `curl`, `git`, `ca-certificates`, `gnupg` and `unzip`.
3. **Install Docker correctly.** The `docker` role creates `/etc/apt/keyrings`, downloads Docker's official GPG key, reads the machine architecture, adds the official Docker CE APT repository, and installs Docker Engine, CLI, containerd, Buildx and the Compose plugin.
4. **Start Docker.** It ensures the Docker service is started and enabled at boot, then runs version checks for Docker, Compose and Buildx.
5. **Prepare the repository directory.** The playbook ensures the parent directory exists, checks whether the checkout already exists, then clones or updates the configured Git repository/ref.
6. **Render production configuration.** Ansible renders `ansible/templates/env.j2` into the configured `infrastructure/.env` on the target. The task sets owner/group to root and mode `0600`, so the environment file is readable only by root.
7. **Validate Compose.** The deploy role runs `docker compose ... config --quiet` before changing the running stack.
8. **Get application images.** Default behavior pulls the published backend/frontend images. If `novacart_rebuild=true`, it builds both images on the target instead.
9. **Start/update services.** It runs Compose `up -d --remove-orphans`.
10. **Wait for the database.** It retries `pg_isready` until PostgreSQL accepts connections.
11. **Wait for the API.** It polls the Django endpoint `/api/health/` from inside the backend container.
12. **Prepare sample product media and data.** If `novacart_seed_demo_data=true`, the media task creates `/app/media/products`, fixes ownership to `app:app`, checks which bundled images are missing, copies only missing files into the backend container/media volume, then runs `/app/seed_products.py`. The seed output is checked for an explicit `SEED_CHANGED=0` or `SEED_CHANGED=1` marker.
13. **Wait for the frontend.** It checks the Nginx `/healthz` endpoint and prints the final Compose service status.

### Ansible variables worth knowing

| Variable | Meaning |
|---|---|
| `novacart_project_dir` | Target checkout directory (default in Ansible vars: `/opt/novacart`) |
| `novacart_repo_version` | Git ref to deploy (default `main`) |
| `novacart_rebuild` | Build on EC2 instead of pulling images |
| `novacart_seed_demo_data` | Enable image/catalog seed task |
| `novacart_allowed_hosts` | Django allowed hosts |
| `novacart_public_url` | Public application origin used for CORS/CSRF/frontend URL |
| `novacart_use_https` | Toggle secure-transport settings |
| `novacart_postgres_password` | Database password; should come from Ansible Vault |
| `novacart_secret_key` | Django secret; should come from Ansible Vault |

### How a teammate can run the legacy Ansible path

Run from a trusted control machine with Ansible installed and SSH access configured. First create a private inventory file from the example and fill in the real host/key. Do not commit that private inventory or real secrets.

```bash
cd ansible
cp inventories/aws/hosts.ini.example inventories/aws/hosts.ini
# Edit hosts.ini with the actual EC2 address and private-key path.
ansible all -i inventories/aws/hosts.ini -m ping
ansible-playbook -i inventories/aws/hosts.ini playbooks/site.yml --syntax-check
ansible-playbook -i inventories/aws/hosts.ini playbooks/site.yml --check
```

After reviewing the check-mode output, a deployment can be run with real secrets supplied securely (prefer Ansible Vault):
```bash
ansible-vault create group_vars/all/vault.yml
# Put vault_novacart_secret_key and vault_novacart_db_password in that encrypted file.
ansible-playbook -i inventories/aws/hosts.ini playbooks/site.yml --ask-vault-pass
```

The example inventory and defaults are documentation scaffolding; verify the target path and the actual Compose file before running against a production host. The current Next.js production path is different and is documented in section 10.

**How to explain Ansible:** “Ansible is our configuration-management layer. One playbook prepares Ubuntu, installs Docker from the official repository, checks out the code, writes a protected environment file, deploys the Compose stack, provisions demo media/data, and waits for database/API/frontend health.”

## 5. Docker — packaging each service

**Purpose:** Docker builds application images that contain the runtime and application dependencies. This makes the build artifact consistent between CI and the server.

### Legacy images

- `backend/Dockerfile`: multi-stage Python 3.12 image. It builds Python wheels in a builder stage, installs only runtime dependencies in the final image, collects Django static files, creates a non-root `app` user, exposes port 8000 and defines a health check.
- `frontend/Dockerfile`: builds the Angular production bundle with Node 20, then copies the static output into an Nginx runtime image. Nginx listens on port 80 and has a `/healthz` check.

### Next.js image

- `nextjs-storefront/Dockerfile`: multi-stage Node 20 Alpine build. It installs dependencies, generates the PostgreSQL Prisma client, builds Next.js, copies the standalone output/static files/Prisma artifacts into the runtime image, creates a non-root `nextjs` user, prepares writable upload/cache directories, and starts migrations + seed + the Next.js server.

**How to explain it:** “Docker packages the application; the Dockerfile is the recipe. Multi-stage builds keep build-only dependencies out of the runtime image and the app runs as a non-root user.”

Useful commands:
```bash
docker build -t novacart-backend:local ./backend
docker build -t novacart-frontend:local ./frontend
docker image ls
docker logs <container>
docker inspect <container>
```

## 6. Docker Compose — multi-container orchestration

**Purpose:** Compose defines how the app, database and network run together on one host. It is the runtime orchestrator used by the EC2 deployment (not Kubernetes).

### Legacy production Compose

File: `infrastructure/docker-compose.yml`.

- `db`: PostgreSQL 16 Alpine with a named persistent database volume and `pg_isready` health check.
- `backend`: Django/Gunicorn API; connects to database service name `db`; exposes port 8000 only to the internal Compose network; mounts the persistent media volume.
- `frontend`: Nginx serves Angular and proxies API requests to the backend; publishes the public HTTP port; reads uploaded media from the shared media volume.
- A bridge network isolates service-to-service communication.
- Named volumes preserve database and media data when containers are recreated.

### Legacy development Compose

File: `infrastructure/docker-compose.dev.yml`. It uses bind mounts and development servers for hot reload, publishes local development ports, and uses development-only credentials. Those values are not production secrets.

### Current Next.js Compose

File: `nextjs-storefront/docker-compose.yml`.

- `db`: PostgreSQL 16 Alpine with a named `postgres_data` volume and readiness check.
- `app`: Next.js application, depends on healthy PostgreSQL, receives its database/auth/admin settings from environment variables, and mounts a named uploads volume.
- Host binding/port are configurable through `APP_BIND_ADDRESS` and `APP_HOST_PORT`. The deployment script uses loopback/port 3000 for smoke testing and changes to public binding/port 80 only for cutover.

Commands:
```bash
# Legacy stack
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml config
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml up -d
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml ps
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml logs -f

# Current Next.js stack (on its host, with its protected env file)
docker compose --project-name novacart-nextjs --env-file ~/.novacart-nextjs.env -f nextjs-storefront/docker-compose.yml ps
```

**Data safety:** `docker compose down` normally keeps named volumes; adding `-v` removes Compose-managed volumes. Never run `docker compose down -v` or `docker system prune --volumes` as a routine cleanup on a data-bearing host.

## 7. PostgreSQL — persistent relational database

**Purpose:** stores application records separately from stateless application containers.

**Legacy application:** Django connects to PostgreSQL using environment variables. Compose waits for `pg_isready`; backend migrations run from its entrypoint when enabled.

**Next.js application:** Prisma connects through `DATABASE_URL`; the container startup runs `prisma migrate deploy` before starting the app.

**Persistence:** the database files live in a named Docker volume, not in the disposable container filesystem. Recreating the database container should reuse the same volume when the same Compose project/volume is retained.

Useful commands:
```bash
docker compose ... exec -T db pg_isready -U novacart -d novacart
docker compose ... exec -T db psql -U novacart -d novacart
```

Never put a real database password in Git, a README, a terminal screenshot or a public issue.

## 8. Docker Hub — image registry

**Purpose:** stores built container images so EC2 can pull a known artifact instead of building from source on every deployment.

The legacy deploy workflow logs in using `DOCKER_USERNAME` and `DOCKER_PASSWORD`, then publishes backend/frontend images tagged with both `sha-<commit>` and `latest`. The SHA tag makes a deployment traceable to a source commit; `latest` is a convenience tag and is less precise.

The current Next.js workflow builds on EC2 from the checked-out repository; it does not publish the Next.js image to Docker Hub in the current workflow.

## 9. Git and GitHub — source control and collaboration

**Git** tracks source changes as commits and branches. **GitHub** hosts the repository, pull requests, reviews, issues and Actions workflows.

Typical team flow:
1. Pull the latest `main`.
2. Create a focused feature/fix branch.
3. Make a small change and run local checks.
4. Commit with a clear message and push the branch.
5. Open a pull request; review the diff and CI results.
6. Merge only after checks and review pass.

Useful commands:
```bash
git status
git switch main
git pull --ff-only
git switch -c docs/devops-handover
git diff
git add docs README.md
git commit -m "docs: add DevOps tooling handover guide"
git push -u origin docs/devops-handover
```

Do not use `git reset --hard` or force-push on shared branches unless the team explicitly agrees and the target changes are understood.

## 10. GitHub Actions — CI/CD automation

GitHub Actions runs repeatable jobs when a push, pull request or manual dispatch matches a workflow trigger. Workflow definitions are YAML files under `.github/workflows/`.

### A. Legacy CI — `.github/workflows/ci.yml`

Triggers on pushes and pull requests to `main`, and manual dispatch.

1. Checks out the repository.
2. Sets up Python 3.12 and installs backend development requirements.
3. Runs Django deployment checks, compiles the seed script, checks for missing migrations and runs pytest.
4. Sets up Node 20 and runs the Angular production build.
5. Builds backend and frontend Docker images without pushing them.

This workflow is the quality gate for the Django/Angular codebase.

### B. Legacy deployment — `.github/workflows/deploy.yml`

The workflow is currently named **Legacy Django/Angular deployment (manual only)** and has a `workflow_dispatch` trigger. It is not triggered automatically by every push.

1. Re-runs backend tests and Angular production build.
2. Logs in to Docker Hub using repository secrets.
3. Builds and pushes backend/frontend images with commit-specific and `latest` tags.
4. Uses the SSH action and EC2 secrets to connect to the host.
5. Fetches/resets the configured checkout, validates that the legacy `infrastructure/.env` exists, pulls images and runs Compose.
6. Waits for the Nginx `/healthz` endpoint.
7. Prepares the media directory, copies bundled product images, runs the Django catalog seed, prints API health and prunes unused images.

This is the old-stack deployment path and should only be manually run when intentionally restoring/updating the legacy application.

### C. Next.js deployment — `.github/workflows/deploy-nextjs.yml`

Triggers on pushes to `main` that change `nextjs-storefront/**` or this workflow, and on manual dispatch.

**Verify job:**
1. Checks out code and installs Node 20 dependencies.
2. Generates the PostgreSQL Prisma client.
3. Runs lint, TypeScript checking, Vitest tests and the production build.

**Deploy job:**
1. Waits for verification to pass.
2. Connects to EC2 through SSH using GitHub secrets.
3. Updates the checkout at `~/DevOps-Project`.
4. Uses the server-only `~/.novacart-nextjs.env` file. If the file does not exist, the script generates random database/auth/admin secrets and writes owner-only credential/config files. Secret values are not meant to be printed to Actions logs.
5. Starts PostgreSQL and builds the Next.js image.
6. Starts a temporary isolated smoke-test container bound to `127.0.0.1:3000`.
7. Checks both `/api/health` and the homepage before touching the existing public frontend.
8. Only after the smoke test passes, stops the legacy frontend, changes the app binding to public port 80, and recreates the Next.js app.
9. Checks the public health endpoint and homepage. If cutover fails, the script attempts to restore the old frontend/backend/database containers and preserve their volumes.
10. On success, stops the old API/database containers but does not delete their volumes.

### D. Separate Next.js CI — `.github/workflows/nextjs-ci.yml`

This workflow includes PostgreSQL as a CI service and checks SQLite/PostgreSQL Prisma migrations, lint, typecheck, tests, build and Docker image build. Its current push trigger is restricted to the named feature branch in the YAML; pull requests are path-filtered. Check the trigger before assuming it runs for every `main` push.

### GitHub Actions secrets used

| Secret | Purpose |
|---|---|
| `EC2_HOST` | EC2 address |
| `EC2_USER` | SSH login user |
| `EC2_SSH_KEY` | SSH private key content |
| `EC2_PORT` | Optional SSH port |
| `DOCKER_USERNAME` | Docker Hub username for legacy image publishing |
| `DOCKER_PASSWORD` | Docker Hub access token for legacy image publishing |
| `DEPLOY_PATH` | Optional legacy checkout path |

Secrets are configured in GitHub repository/environment settings. The workflow references them; their values must never be committed or echoed.

**How to explain CI vs CD:** “CI checks that code can be built and tested. CD takes a verified build and deploys it to the server. Our workflows separate those stages so a failed test prevents deployment.”

## 11. Nginx — web server and reverse proxy (legacy stack)

Nginx is the web entry point in the Angular/Django deployment. It serves the compiled Angular files, routes API/static requests to the backend service, and serves uploaded media from the shared volume. The frontend container exposes port 80 and provides `/healthz`.

In the Next.js deployment, the Next.js container itself is bound to host port 80 by the deployment script; do not describe the legacy Nginx proxy as the active Next.js ingress unless the live host configuration has changed.

## 12. Python, Node.js and package managers

These are application build/runtime toolchains rather than infrastructure orchestrators.

- **Python 3.12 / pip:** installs Django, DRF, Gunicorn and test dependencies; used by the backend Docker build and CI.
- **Node.js 20 / npm:** builds the Angular frontend and the Next.js app; installs dependencies from package manifests/lockfiles.
- **Prisma CLI:** generates database client code and applies PostgreSQL migrations for the Next.js app.
- **Vitest:** runs the Next.js unit tests; **pytest** runs backend tests; TypeScript checking validates the Next.js TypeScript project.

## 13. Kubernetes — optional, not the production deployment path

The repository contains Kubernetes manifests under `infrastructure/k8s/` for a possible cluster such as EKS, k3s or minikube. They describe a namespace, ConfigMap/Secret pattern, PostgreSQL StatefulSet/PVC, backend Deployment/Service, frontend Deployment/LoadBalancer Service and optional Ingress.

The repository documentation explicitly identifies Docker Compose on one EC2 host as the supported deployment path. Kubernetes is an optional baseline; do not claim that this project was deployed to an EKS/Kubernetes cluster without a real cluster rollout record.

Useful inspection commands (only when a cluster is intentionally configured):
```bash
kubectl get nodes
kubectl get pods -n novacart
kubectl rollout status deployment/novacart-backend -n novacart
```

## 14. Prometheus and Grafana — optional monitoring demo

The repository has an optional `infrastructure/monitoring-demo/` area. It is a demonstration/extension area, not evidence by itself that production monitoring is deployed. Inspect its Compose/configuration files before presenting exact metrics, exporters, dashboards or running services. Do not claim live alerts or monitoring coverage unless those services are running and verified.

## 15. Media upload and file permissions — practical troubleshooting example

A product image is not just a file in the repository: it must be placed in the path the application serves, inside the correct container/volume, with permissions that allow the application or web server to read it.

The legacy Ansible media role demonstrates the sequence:
1. Create `/app/media/products` in the backend container.
2. Set ownership to the non-root application user `app:app`.
3. Check whether each image already exists.
4. Copy only missing images from the Ansible role's bundled files into the container's mounted media volume.
5. Run the catalog seed script after media is ready.

During manual Docker troubleshooting, a copy attempt failed because the target media directory did not exist / could not be written by the current user. The correct diagnostic order is: inspect the container, create the target directory as root if needed, assign ownership to the app user, then copy the file and verify it from the serving path.

For the Next.js app, uploads use the named Compose volume mounted at `/app/public/uploads`; the Dockerfile prepares that directory for the non-root runtime user.

## 16. Environment variables and secret management

There are two separate configuration paths:

- **Legacy Django/Angular:** Ansible renders `infrastructure/.env` from `ansible/templates/env.j2`; the Compose stack reads it. Keep production `SECRET_KEY` and `POSTGRES_PASSWORD` out of Git. Ansible Vault is the documented secure variable store.
- **Next.js:** the deployment workflow reads `~/.novacart-nextjs.env` from the EC2 home directory. It contains database/auth/admin configuration and is protected with mode `0600`. The separate admin credentials file is also owner-only.

Rules:
- Commit only `.env.example` templates with placeholders, never real `.env` files.
- Never print secrets in Actions logs.
- Do not put a real admin password in this guide, README, issue or commit.
- Rotate a secret if it was exposed in a log, commit or screenshot.
- A GitHub repository secret and an EC2 environment file are different storage locations; changing one does not automatically change the other.

## 17. Operational verification checklist

Before saying “the deployment is healthy”, collect evidence for each layer:

```bash
# On EC2
docker ps
docker compose --project-name novacart-nextjs --env-file ~/.novacart-nextjs.env -f ~/DevOps-Project/nextjs-storefront/docker-compose.yml ps
curl -fsS http://127.0.0.1/api/health
curl -fsS -o /dev/null -w '%{http_code}\n' http://127.0.0.1/
```

For the legacy stack, use its own Compose file and `/api/health/` + `/healthz` endpoints. Do not mix legacy and Next.js service names or health paths.

In GitHub Actions, inspect the exact run for the deployed commit and confirm both the verify and deploy jobs completed successfully. A green CI run alone does not prove that the production deployment succeeded.

## 18. Who owns what? Suggested team split

| Team area | Main files | What that person should be able to explain |
|---|---|---|
| Cloud/Infrastructure | EC2, `docs/AWS_DEPLOYMENT.md`, inventories | VM, network/security group, SSH access, host health |
| Configuration management | `ansible/` | inventory, playbook order, roles, variables, templates, idempotency |
| Containers | Dockerfiles, Compose files | image build, runtime user, ports, networks, health checks, volumes |
| Database | Compose DB service, Django migrations, Prisma schemas | persistence, readiness, migrations, backup/restore |
| Backend | `backend/` | Django API, Gunicorn, health endpoint, tests |
| Frontend/Web | `frontend/`, Nginx config, `nextjs-storefront/src/` | Angular/Nginx legacy path and Next.js current storefront |
| CI/CD | `.github/workflows/` | triggers, jobs, secrets, artifacts/images, SSH deploy, smoke test, rollback |
| Registry | Docker Hub image references | tags, commit traceability, pull vs build |
| Orchestration extension | `infrastructure/k8s/` | optional Kubernetes resources; not the current production path |
| Monitoring extension | `infrastructure/monitoring-demo/` | optional demo; verify before claiming production use |

## 19. Short project explanation for a presentation

“NovaCart is hosted on AWS EC2 running Ubuntu. We use GitHub for source control and GitHub Actions for automated checks and deployment. Docker builds isolated application images, and Docker Compose runs the web app and PostgreSQL with persistent volumes. The legacy Django/Angular stack has Ansible roles that automate OS preparation, Docker installation, environment rendering, Compose deployment, media setup and health checks. The newer Next.js storefront has its own CI/deployment workflow: it verifies the code, builds the app, runs a private smoke test, then performs a controlled port-80 cutover with a rollback path. Kubernetes and the monitoring demo are optional repository extensions, not the default production runtime.”

---

## 20. Source files to read alongside this guide

- `README.md` — project overview and quick start.
- `docs/AWS_DEPLOYMENT.md` — manual EC2/Compose deployment and operations.
- `ansible/README.md` — Ansible prerequisites and runbook.
- `ansible/playbooks/site.yml` — main Ansible orchestration.
- `ansible/roles/` — actual role tasks.
- `infrastructure/docker-compose.yml` — legacy production services.
- `nextjs-storefront/docker-compose.yml` — current Next.js services.
- `.github/workflows/` — exact CI/CD triggers and steps.
- `infrastructure/k8s/README.md` — optional Kubernetes baseline.
