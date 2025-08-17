#!/bin/bash

# One-time image grid drawing logic (BEFORE starting server)
if [ ! -f .drawing_done9 ]; then
  echo "🧪 Testing backend search logic..."
  python test_backend_search.py
  echo "🎯 Running comprehensive debug..."
  python comprehensive_debug.py
  touch .drawing_done9
fi

# Inicia a recarga de pixels em background
python manage.py pixel_recharge &

# Inicia o servidor Django/Daphne
daphne -b 0.0.0.0 -p 8000 core.asgi:application