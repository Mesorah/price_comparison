#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
python manage.py migrate --noinput
python manage.py collectstatic --noinput
exec gunicorn project.wsgi:application --bind 127.0.0.1:8000 --workers 2 --timeout 30
