#!/bin/bash

# One-time image grid drawing logic (BEFORE starting server)
if [ ! -f .drawing_done5 ]; then
  echo "🟢 Drawing HUGE GREEN test square..."
  python draw_huge_test.py
  touch .drawing_done5
fi

# Inicia a recarga de pixels em background
python manage.py pixel_recharge &

# Inicia o servidor Django/Daphne
daphne -b 0.0.0.0 -p 8000 core.asgi:application