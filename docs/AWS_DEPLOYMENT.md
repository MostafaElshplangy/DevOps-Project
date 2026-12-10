# Deploying NovaCart to AWS EC2

Target setup: **one Ubuntu EC2 instance + Docker Compose + Docker Hub**, served
over **HTTP** (no domain required). The code is already TLS-ready if you add a
certificate later.

---

## 0. What you need

- An AWS account and permission to create EC2 instances and security groups.
- This GitHub repository (public clone works without extra credentials).
- A Docker Hub account that can push to `mostafaelshplangy/novacart-*`
  (or your own image names, see step 5).

Estimated cost: one `t3.small` (2 vCPU / 2 GB) is enough for the demo.

---

## 1. Create the EC2 instance

1. AWS Console → **EC2 → Launch instance**.
2. **Name**: `novacart`.
3. **AMI**: Ubuntu Server 24.04 LTS (64-bit x86).
4. **Instance type**: `t3.small` (minimum `t3.micro` for a quick demo).
5. **Key pair**: create one (`novacart-ec2`) and download the `.pem` file.
6. **Network settings → Edit → Security group**:

   | Type | Port | Source | Why |
   | --- | --- | --- | --- |
   | SSH | 22 | *My IP* | administration |
   | HTTP | 80 | 0.0.0.0/0 | the application |
   | HTTPS | 443 | 0.0.0.0/0 | future TLS (optional) |

   > Do **not** expose 5432 (PostgreSQL) or 8000; the database and backend are
   > only reachable inside the Docker network.

7. **Storage**: 20 GB gp3.
8. Launch and note the **Public IPv4 address** / **Public IPv4 DNS**.

---

## 2. Connect and install Docker

```bash
chmod 400 ~/Downloads/novacart-ec2.pem
ssh -i ~/Downloads/novacart-ec2.pem ubuntu@<EC2_PUBLIC_IP>
```

Install Docker Engine + Compose plugin from the official repository:

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg git
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo $VERSION_CODENAME) stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker ubuntu   # log out/in (or run: newgrp docker)
docker compose version           # v2.x
```

Alternative: use the provided Ansible playbook instead of this section — see
[`ansible/README.md`](../ansible/README.md).

---

## 3. Get the code onto the server

```bash
sudo mkdir -p /opt/novacart
sudo chown "$USER":"$USER" /opt/novacart
cd /opt/novacart
git clone https://github.com/MostafaElshplangy/DevOps-Project.git .
```

The `deploy.yml` workflow expects `/opt/novacart` (override with the
`DEPLOY_PATH` secret).

---

## 4. Create the production environment file

```bash
cd /opt/novacart
cp infrastructure/.env.example infrastructure/.env
chmod 600 infrastructure/.env
nano infrastructure/.env
```

At minimum change:

```dotenv
SECRET_KEY=<output of: python3 -c "import secrets;print(secrets.token_urlsafe(50))">
POSTGRES_PASSWORD=<strong password>

DEBUG=False
ALLOWED_HOSTS=<EC2_PUBLIC_IP>,<EC2_PUBLIC_DNS>,localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://<EC2_PUBLIC_IP>
CSRF_TRUSTED_ORIGINS=http://<EC2_PUBLIC_IP>
FRONTEND_URL=http://<EC2_PUBLIC_IP>
HTTP_PORT=80
IMAGE_TAG=latest
```

> `ALLOWED_HOSTS` must contain the host you type in the browser (IP or DNS).
> Using both means either form works.

---

## 5. First deployment

```bash
cd /opt/novacart
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml pull
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml up -d
```

If the images are not published yet, build locally instead:

```bash
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml up -d --build
```

Create the first admin user:

```bash
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml \
  exec -T backend python manage.py createsuperuser
```

Verify:

```bash
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml ps
curl -fsS http://127.0.0.1/api/health/ ; echo
curl -fsS -o /dev/null -w '%{http_code}\n' http://127.0.0.1/
```

Open `http://<EC2_PUBLIC_IP>/` in a browser. Django admin lives at
`/django-admin/`; the Angular admin panel (users, products, categories, orders)
is at `/admin/` and uses the same admin account.

Optional demo catalog:

```bash
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml \
  exec -T backend python manage.py shell < ansible/roles/deploy/files/seed_novacart.py
```

---

## 6. Enable continuous deployment from GitHub

1. Push your images once from your machine (or let the workflow do it):

   ```bash
   docker login
   docker build -t mostafaelshplangy/novacart-backend:latest backend
   docker build -t mostafaelshplangy/novacart-frontend:latest frontend
   docker push mostafaelshplangy/novacart-backend:latest
   docker push mostafaelshplangy/novacart-frontend:latest
   ```

2. Add repository secrets (GitHub → **Settings → Secrets and variables → Actions**):

   | Secret | Value |
   | --- | --- |
   | `DOCKER_USERNAME` | Docker Hub username |
   | `DOCKER_PASSWORD` | Docker Hub access token (not your password) |
   | `EC2_HOST` | EC2 public IP or DNS |
   | `EC2_USER` | `ubuntu` |
   | `EC2_SSH_KEY` | full content of `novacart-ec2.pem` (including BEGIN/END lines) |
   | `EC2_PORT` | optional, default `22` |
   | `DEPLOY_PATH` | optional, default `/opt/novacart` |

3. Create an **Environment** named `production` (Settings → Environments) if you
   want manual approval before deploys.

4. Push to `main` (or run **Actions → Deploy to AWS EC2 → Run workflow**).
   The workflow:
   - verifies the backend tests and the Angular production build,
   - builds and pushes `sha-<commit>` + `latest` images,
   - SSHes to EC2, `git reset --hard origin/main`, `docker compose pull`, `up -d`,
   - waits for `/healthz` and prints the backend health response.

---

## 7. Ansible alternative (no manual steps on the server)

From your laptop, with the repository cloned and Ansible installed:

```bash
cd ansible
cp inventories/aws/hosts.ini.example inventories/aws/hosts.ini
# edit ansible_host / key path
ansible-playbook playbooks/site.yml -i inventories/aws/hosts.ini \
  -e novacart_secret_key="$(python3 -c 'import secrets;print(secrets.token_urlsafe(50))')" \
  -e novacart_postgres_password='strong-password' \
  -e novacart_allowed_hosts='<EC2_PUBLIC_IP>' \
  -e novacart_public_url='http://<EC2_PUBLIC_IP>'
```

The playbook installs Docker CE, clones/updates the repo, renders
`infrastructure/.env`, pulls images, starts the stack, seeds demo data and
verifies both health endpoints.

---

## 8. Operations

### Logs

```bash
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml logs -f backend
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml logs -f frontend
```

### Restart / stop

```bash
# restart one service
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml restart backend

# stop everything (keeps volumes/data)
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml down
```

### Update

```bash
cd /opt/novacart
git pull --ff-only
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml pull
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml up -d --remove-orphans
```

### Roll back to a previous image

Every CI build is tagged with `sha-<commit>`:

```bash
cd /opt/novacart
sed -i 's/^IMAGE_TAG=.*/IMAGE_TAG=sha-<previous-commit>/' infrastructure/.env
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml pull
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml up -d
```

### Database backup / restore

```bash
# backup
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml \
  exec -T db pg_dump -U novacart novacart | gzip > "novacart-$(date +%F).sql.gz"

# restore
gunzip -c novacart-YYYY-MM-DD.sql.gz | \
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml \
  exec -T db psql -U novacart -d novacart
```

Schedule the backup command with cron and copy the dump to S3 for durability.

### Migrations

Run automatically on backend start (`RUN_MIGRATIONS=true`). Manual:

```bash
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml \
  exec -T backend python manage.py migrate
```

---

## 9. Add HTTPS later (optional)

Easiest path once you have a domain pointing at the instance:

```bash
sudo apt-get install -y certbot
sudo certbot certonly --standalone -d novacart.example.com
```

Then mount the certificates into the frontend container, add a `listen 443 ssl`
server block to `frontend/nginx.conf`, redirect 80 → 443, and set in
`infrastructure/.env`:

```dotenv
USE_HTTPS=true
ALLOWED_HOSTS=novacart.example.com
CORS_ALLOWED_ORIGINS=https://novacart.example.com
CSRF_TRUSTED_ORIGINS=https://novacart.example.com
FRONTEND_URL=https://novacart.example.com
```

Restart the stack. Django will enable secure cookies, HSTS and SSL redirect.

---

## 10. Troubleshooting

| Symptom | Check |
| --- | --- |
| `DisallowedHost` in backend logs | `ALLOWED_HOSTS` in `infrastructure/.env` includes the exact host in the browser |
| Browser shows 502 on `/api/` | `docker compose ... ps`; backend must be `healthy`; check `docker compose ... logs backend` |
| `POSTGRES_PASSWORD must be set` | `infrastructure/.env` missing or not passed via `--env-file` |
| Login/registration fails with CSRF | `CSRF_TRUSTED_ORIGINS` / `CORS_ALLOWED_ORIGINS` must match scheme + host |
| Images return 404 | media volume mounted at `/usr/share/nginx/media`; upload file exists in `backend` container at `/app/media` |
| Deploy workflow SSH fails | key must be the full PEM including header/footer; security group allows your GitHub runner (0.0.0.0/0 on 22 or use a self-hosted runner) |
| Out of disk | `docker system prune -af --volumes` (⚠ removes unused volumes; never prune the DB volume) |

### Inspect containers and volumes

```bash
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml ps
docker volume ls | grep novacart
docker inspect novacart_backend --format '{{.State.Health.Status}}'
```
