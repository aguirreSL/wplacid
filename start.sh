#!/bin/bash

# One-time image grid drawing logic (BEFORE starting server)
if [ ! -f .drawing_done6 ]; then
  echo "🎯 Drawing pixels EXACTLY where frontend is looking..."
  python debug_exact_region.py
  touch .drawing_done6
fi

# Inicia a recarga de pixels em background
python manage.py pixel_recharge &

# Inicia o servidor Django/Daphne
daphne -b 0.0.0.0 -p 8000 core.asgi:application