#!/bin/bash

# One-time image conversion (BEFORE starting server)
if [ ! -f .image_converted ]; then
  echo "🖼️  Converting image_to_draw.jpg to grid pixels..."
  python image_to_grid.py
  touch .image_converted
fi

# Inicia a recarga de pixels em background
python manage.py pixel_recharge &

# Inicia o servidor Django/Daphne
daphne -b 0.0.0.0 -p 8000 core.asgi:application