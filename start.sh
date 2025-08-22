#!/bin/bash

# Cria migrações se necessário
python manage.py makemigrations --noinput

# Executa migrações
python manage.py migrate --noinput

# Coleta arquivos estáticos
python manage.py collectstatic --noinput

# Inicia a recarga de pixels em background
python manage.py pixel_recharge &

# Inicia o servidor Django/Daphne usando a porta do Railway
daphne -b 0.0.0.0 -p ${PORT:-8000} core.asgi:application