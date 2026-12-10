# AWS EC2 deployment

The Next.js app is isolated at `/opt/novacart-nextjs`, separate from the existing Django/Angular deployment.

## One-time Ubuntu setup
1. Use Ubuntu 22.04/24.04 and allow SSH 22, HTTP 80 and HTTPS 443.
2. Install Docker Engine and the Docker Compose plugin.
3. Create the deployment directory and clone:
   ```bash
   sudo mkdir -p /opt/novacart-nextjs/repo
   sudo chown -R ubuntu:ubuntu /opt/novacart-nextjs
   git clone https://github.com/MostafaElshplangy/DevOps-Project.git /opt/novacart-nextjs/repo
   ```
4. Create `/opt/novacart-nextjs/.env` with strong `POSTGRES_PASSWORD`, `AUTH_SECRET`, `ADMIN_PASSWORD`, `NEXTAUTH_URL=https://store.example.com`, and `ADMIN_EMAIL=admin@demo.com`. Never commit this file.
5. Point the DNS A record to the EC2 public IP.
6. Install Nginx and Certbot. Replace `store.example.com` in `nginx/novacart.conf`, enable the site, then run `sudo certbot --nginx -d store.example.com`.

## GitHub Actions
Set repository secrets `EC2_HOST`, `EC2_USER`, and `EC2_SSH_KEY`. Optional `EC2_PORT` defaults to 22. The workflow uses the isolated directory and runs PostgreSQL migrations before serving traffic.

## Verify
Check `https://store.example.com/health`; HTTP 200 means the app can reach PostgreSQL. Do not merge the deployment workflow into main until host, DNS, env file and secrets are ready and deployment is explicitly approved.