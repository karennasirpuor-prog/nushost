#!/usr/bin/env bash
set -o errexit

python -m pip install --upgrade pip
python -m pip install -r requirements-web.txt
python manage.py collectstatic --noinput
