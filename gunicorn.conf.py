"""
Gunicorn configuration for production
"""
import multiprocessing
import os

# Server socket
bind = f"0.0.0.0:{os.getenv('PORT', '5000')}"
backlog = 2048

# Worker processes
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = 'sync'
worker_connections = 1000
timeout = 120
keepalive = 5

# Restart workers after this many requests (prevent memory leaks)
max_requests = 1000
max_requests_jitter = 50

# Logging
accesslog = os.getenv('ACCESS_LOG', 'logs/access.log')
errorlog = os.getenv('ERROR_LOG', 'logs/error.log')
loglevel = os.getenv('LOG_LEVEL', 'info')
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Process naming
proc_name = 'reportguard'

# Server mechanics
daemon = False
pidfile = None
umask = 0
user = None
group = None
tmp_upload_dir = None

# SSL (if needed)
keyfile = os.getenv('SSL_KEYFILE', None)
certfile = os.getenv('SSL_CERTFILE', None)

# Preload app for better performance
preload_app = True

# Graceful timeout
graceful_timeout = 30

def on_starting(server):
    """Called just before the master process is initialized"""
    print("Starting Gunicorn server...")

def on_reload(server):
    """Called to recycle workers during a reload"""
    print("Reloading Gunicorn server...")

def when_ready(server):
    """Called just after the server is started"""
    print(f"Gunicorn server is ready. Listening on {bind}")

def on_exit(server):
    """Called just before exiting Gunicorn"""
    print("Shutting down Gunicorn server...")
