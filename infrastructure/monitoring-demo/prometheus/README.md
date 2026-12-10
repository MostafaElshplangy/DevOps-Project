# Monitoring demo (optional)

A standalone Prometheus / Grafana / Alertmanager + node-exporter stack for
experimenting with metrics. It is **not** part of
`infrastructure/docker-compose.yml` and is not deployed by CI or Ansible.

```bash
cd infrastructure/monitoring-demo/prometheus
docker compose up -d

# Prometheus  http://localhost:9090
# Grafana     http://localhost:3000   (default admin / admin — change it)
# Alertmanager http://localhost:9093
```

Notes:

- The NovaCart backend does not expose Prometheus metrics yet; only Prometheus
  itself and node-exporter (host metrics) are scraped.
- Grafana starts with the default `admin/admin` credentials. Change the password
  and do **not** expose ports 3000/9090/9093/9100 publicly on an EC2 instance —
  restrict the security group to your own IP or use an SSH tunnel.
- Alertmanager has no receivers configured, so alerts are only visible in its UI.
- Images are pinned for reproducibility; bump them deliberately.
