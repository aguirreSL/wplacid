#!/bin/bash

echo "[START] Iniciando aplicação..."

# Executa migrações
echo "[START] Executando migrações..."
python manage.py migrate --noinput

# Coleta arquivos estáticos
echo "[START] Coletando arquivos estáticos..."
python manage.py collectstatic --noinput

# Inicia a recarga de pixels em background
echo "[START] Iniciando pixel_recharge..."
python manage.py pixel_recharge &

# Inicia o servidor Django/Daphne usando a porta do Railway
echo "[START] PORT environment variable: $PORT"
echo "[START] Railway expects port 8000, forcing port 8000..."
daphne -b 0.0.0.0 -p 8000 core.asgi:application