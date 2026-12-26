#!/usr/bin/env bash
# Render build step: install, gather static files, update the database,
# and make sure the admin account exists.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input
python manage.py ensure_admin
