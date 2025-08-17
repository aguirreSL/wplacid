#!/bin/bash

# One-time image grid drawing logic (BEFORE starting server)
if [ ! -f .drawing_done3 ]; then
  echo "🎨 Starting simple test drawing..."
  python simple_draw_test.py
  echo "🔍 Checking if pixels were saved..."
  python check_redis_pixels.py
  touch .drawing_done3
fi

# Inicia a recarga de pixels em background
python manage.py pixel_recharge &

# Inicia o servidor Django/Daphne
daphne -b 0.0.0.0 -p 8000 core.asgi:application