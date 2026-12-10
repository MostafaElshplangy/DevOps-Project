"""Gunicorn configuration for the NovaCart backend.

Every value can be overridden with an environment variable, which keeps the
same image usable on a laptop, on EC2 and on Kubernetes.
"""

import multiprocessing
import os


def _int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


bind = os.getenv("GUNICORN_BIND", "0.0.0.0:8000")
workers = _int("GUNICORN_WORKERS", max(2, multiprocessing.cpu_count() * 2 + 1))
threads = _int("GUNICORN_THREADS", 2)
worker_class = os.getenv("GUNICORN_WORKER_CLASS", "sync")
timeout = _int("GUNICORN_TIMEOUT", 120)
graceful_timeout = _int("GUNICORN_GRACEFUL_TIMEOUT", 30)
keepalive = _int("GUNICORN_KEEPALIVE", 5)
max_requests = _int("GUNICORN_MAX_REQUESTS", 1000)
max_requests_jitter = _int("GUNICORN_MAX_REQUESTS_JITTER", 100)

accesslog = "-"
errorlog = "-"
loglevel = os.getenv("GUNICORN_LOG_LEVEL", "info")
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(L)s'

# Trust X-Forwarded-* headers coming from the Nginx container / AWS load balancer.
forwarded_allow_ips = os.getenv("FORWARDED_ALLOW_IPS", "*")
