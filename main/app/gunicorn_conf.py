import multiprocessing
import os

bind = "0.0.0.0:8000"
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = 'sync'
timeout = 120
accesslog = "-"
errorlog = "-"
loglevel = "info"
proc_name = "flask_api_gunicorn"

