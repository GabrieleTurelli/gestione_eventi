#!/bin/sh

python3 manage.py migrate
python3 manage.py seed
# il flag & fa runnare il comando in background
python3 manage.py tailwind start &
exec python3 manage.py runserver 0.0.0.0:8000

