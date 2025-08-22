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
echo "[START] Iniciando servidor Daphne na porta ${PORT}..."
daphne -b 0.0.0.0 -p $PORT core.asgi:application