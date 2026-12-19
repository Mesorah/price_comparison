@echo off
cd /d %~dp0
call venv\Scripts\activate
python manage.py migrate --noinput
python manage.py collectstatic --noinput
waitress-serve --listen=127.0.0.1:8000 project.wsgi:application
