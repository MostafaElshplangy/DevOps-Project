# AWS EC2 deployment

This Next.js service is isolated from the existing Django/Angular deployment and uses `/opt/novacart-nextjs`.

## One-time Ubuntu setup
1. Use Ubuntu 22.04/24.04. Allow inbound SSH 22, HTTP 80 and HTTPS 443.
2. Install Docker Engine and the Docker Compose plugin.
3. Create the app directory and checkout the repository:
   ```bash
   sudo mkdir -p /opt/novacart-nextjs/repo
   sudo chown -R ubuntu:ubuntu /opt/novacart-nextjs
   git clone https://github.com/MostafaElshplangy/DevOps-Project.git /opt/novacart-nextjs/repo
   ```
4. Create `/opt/novacart-nextjs/.env` with strong `POSTGRES_PASSWORD`, `AUTH_SECRET`, `ADMIN_PASSWORD`, `NEXTAUTH_URL=https://store.example.com` and `ADMIN_EMAIL=admin@demo.com`. Do not commit it.
5. Point the DNS A record for your hostname to the EC2 public IP.
6. Install Nginx and Certbot. Replace `store.example.com` in `nginx/novacart.conf`, install it under `/etc/nginx/sites-available/`, enable the site and run `sudo certbot --nginx -d store.example.com`.

## GitHub Actions
Add repository secrets `EC2_HOST`, `EC2_USER`, and `EC2_SSH_KEY`. Optional `EC2_PORT` defaults to 22. The workflow deploys to the separate directory above and runs PostgreSQL migrations before the service starts.

## Verify
Open `https://store.example.com/health`. The endpoint returns HTTP 200 when the application can reach PostgreSQL.

Do not merge the deployment workflow into `main` until the host, DNS, environment file and secrets are configured and the deployment is explicitly approved.