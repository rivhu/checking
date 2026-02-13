"""
Gunicorn configuration file for production deployment
Place this file in the project root directory
"""

import os
import multiprocessing

# ========== Server Socket ==========
bind = "0.0.0.0:8000"  # Listen on all interfaces on port 8000
backlog = 2048

# ========== Worker Processes ==========
# Use 2 * CPU_count + 1 worker processes
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"  # Use sync workers for Django
worker_connections = 1000
timeout = 30
keepalive = 2

# ========== Logging ==========
accesslog = "/var/log/gunicorn/access.log"
errorlog = "/var/log/gunicorn/error.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# ========== Process Naming ==========
proc_name = "pharmacy_gunicorn"

# ========== Server Mechanics ==========
daemon = False  # We'll use systemd to manage the process
pidfile = "/var/run/gunicorn.pid"
umask = 0
user = "www-data"
group = "www-data"
tmp_upload_dir = None

# ========== SSL (if using gunicorn directly with SSL) ==========
# Uncomment if not using Nginx (recommended to use Nginx for SSL termination)
# keyfile = "/path/to/keyfile"
# certfile = "/path/to/certfile"

# ========== Application Settings ==========
paste = None
on_starting = None
when_ready = None
pre_fork = None
post_fork = None
post_worker_exit = None
worker_abort = None
pre_exec = None
post_exec = None
pre_reload = None
post_reload = None

# ========== Server Hooks ==========
def on_starting(server):
    print(f"Gunicorn server is starting (workers: {workers})")

def when_ready(server):
    print("Gunicorn server is ready. Spawning workers")

def post_fork(server, worker):
    server.log.info("Worker spawned (pid: %s)", worker.pid)
