# NovaCart — Ansible Automation

Ansible installs Docker, renders the production `.env`, deploys the Docker
Compose stack and verifies both health endpoints. It works against a local VM
and against a remote **AWS EC2** instance.

## Structure

```
ansible/
├── ansible.cfg
├── group_vars/all.yml          # defaults (images, ports, DB, URLs)
├── templates/env.j2            # renders infrastructure/.env
├── inventories/
│   ├── local/hosts.ini
│   └── aws/hosts.ini.example   # copy to hosts.ini and edit
├── playbooks/site.yml
└── roles/
    ├── common/                 # base packages
    ├── docker/                 # official Docker CE repo + Engine + Compose + Buildx
    └── deploy/                 # compose pull/up, health checks, media + demo seed
```

## Prerequisites

- Ansible 2.14+ on the control machine
- SSH access (with sudo) to an Ubuntu 22.04/24.04 target
- The target can reach Docker Hub and GitHub

```bash
python3 -m pip install --user ansible
ansible-galaxy collection install community.docker    # optional, not required
```

## Deploy to AWS EC2

1. Launch an Ubuntu 24.04 instance, open ports 22/80 in its security group, and
   download the key pair.
2. Create an inventory:

   ```bash
   cd ansible
   cp inventories/aws/hosts.ini.example inventories/aws/hosts.ini
   ```

   ```ini
   [novacart]
   ec2-instance ansible_host=203.0.113.10 ansible_user=ubuntu

   [novacart:vars]
   ansible_ssh_private_key_file=~/.ssh/novacart-ec2.pem
   ansible_python_interpreter=/usr/bin/python3
   novacart_project_dir=/opt/novacart
   ```

3. Run the playbook. Pass the public IP so `ALLOWED_HOSTS`, CORS and CSRF are
   configured correctly, and pass secrets (or put them in
   `group_vars/all/vault.yml` with `ansible-vault`):

   ```bash
   ansible-playbook playbooks/site.yml -i inventories/aws/hosts.ini \
     -e novacart_secret_key="$(python3 -c 'import secrets;print(secrets.token_urlsafe(50))')" \
     -e novacart_postgres_password='strong-password' \
     -e novacart_allowed_hosts='203.0.113.10' \
     -e novacart_public_url='http://203.0.113.10'
   ```

   Result: `http://203.0.113.10/` serves the app; `http://203.0.113.10/api/health/`
   returns `{"status": "ok", ...}`.

### Recommended: vault for secrets

```bash
ansible-vault create group_vars/all/vault.yml
# vault.yml:
#   vault_novacart_secret_key: "..."
#   vault_novacart_db_password: "..."
ansible-playbook playbooks/site.yml -i inventories/aws/hosts.ini --ask-vault-pass
```

`group_vars/all.yml` already reads `vault_novacart_secret_key` and
`vault_novacart_db_password` when present.

## Deploy locally (VM / WSL)

```bash
cd ansible
ansible-playbook playbooks/site.yml \
  -e novacart_project_dir="$(cd .. && pwd)" \
  -e novacart_debug=false
```

Local installation uses the official Docker repository and requires sudo
(`become: true` on the play).

## Common options

| Variable | Default | Description |
| --- | --- | --- |
| `novacart_project_dir` | `/opt/novacart` | Repo checkout on the target |
| `novacart_repo_version` | `main` | Git ref to deploy |
| `novacart_http_port` | `80` | Public HTTP port |
| `novacart_rebuild` | `false` | Build images locally instead of pulling |
| `novacart_seed_demo_data` | `true` | Seed demo seller/categories/products |
| `novacart_allowed_hosts` | host IP + localhost | Django `ALLOWED_HOSTS` |
| `novacart_public_url` | `http://<host>` | CORS/CSRF/frontend URL |
| `novacart_use_https` | `false` | Enable secure cookies/HSTS later |
| `novacart_image_tag` | `latest` | Docker image tag to deploy |

Example — rebuild from source after changing code:

```bash
ansible-playbook playbooks/site.yml -i inventories/aws/hosts.ini \
  -e novacart_rebuild=true
```

## What the deploy role does

1. Validates `docker compose config`.
2. `docker compose pull` (or `build` when `novacart_rebuild=true`).
3. `docker compose up -d --remove-orphans`.
4. Waits for PostgreSQL (`pg_isready`).
5. Waits for the backend `/api/health/`.
6. Copies bundled product images into the media volume and seeds demo data.
7. Waits for the frontend `/healthz`.
8. Prints `docker compose ps`.

## Idempotency

Repeated runs do not recreate containers unless their configuration or image
changed, and the seed script preserves existing rows. Package cache updates and
`docker pull` may legitimately report changes.

## Stop / inspect

```bash
ansible -i inventories/aws/hosts.ini novacart -m command \
  -a "docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml down" \
  -b --chdir /opt/novacart
```

## Notes

- `DEBUG=false` is rendered by default; credentials belong in `.env` (managed by
  the playbook) and never in git.
- The stack is exposed on HTTP; see `docs/AWS_DEPLOYMENT.md` §9 to add TLS.
- The legacy `docker-compose.override.yml` and local `127.0.0.1` bindings were
  removed; the playbook now targets the production compose file directly.
