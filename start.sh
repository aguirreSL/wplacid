#!/bin/bash
# # Cria migrações se necessário
# python manage.py makemigrations --noinput

echo "[START] Iniciando aplicação..."

# Executa migrações
echo "[START] Executando migrações..."
python manage.py migrate --noinput

# Coleta arquivos estáticos
echo "[START] Coletando arquivos estáticos..."
python manage.py collectstatic --noinput

# NÃO inicia pixel_recharge em background para debug
echo "[START] Pulando pixel_recharge para debug..."
# # Inicia a recarga de pixels em background
# python manage.py pixel_recharge &


# Inicia o servidor Django/Daphne usando a porta do Railway
echo "[START] PORT environment variable: $PORT"
echo "[START] Iniciando servidor na porta ${PORT}..."
daphne -b 0.0.0.0 -p $PORT core.asgi:application