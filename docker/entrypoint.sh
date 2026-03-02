#!/bin/sh
set -e
cd /app
python manage.py runserver 0.0.0.0:8000 &
exec nginx -g "daemon off;"
