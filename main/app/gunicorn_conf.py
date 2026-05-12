import multiprocessing
import os

bind = "0.0.0.0:8000"
workers = 1  # single worker required — frame buffer and recording state live in-process
worker_class = 'sync'
timeout = 120
accesslog = "-"
errorlog = "-"
loglevel = "info"
proc_name = "flask_api_gunicorn"

