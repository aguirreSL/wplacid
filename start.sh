#!/bin/bash

# One-time image conversion (BEFORE starting server)
if [ ! -f .image_converted ]; then
  echo "🖼️  Converting image_to_draw.jpg to grid pixels..."
  python image_to_grid.py
  touch .image_converted
fi

# One-time FULL RESOLUTION image conversion (BEFORE starting server)
if [ ! -f .image_full_res_converted ]; then
  echo "🔥 Converting image_to_draw.jpg to FULL RESOLUTION (3024x1964 pixels)..."
  echo "⚠️  This will take several minutes and create ~6 million pixels!"
  python image_to_grid_high_res.py
  touch .image_full_res_converted
fi

# Inicia a recarga de pixels em background
python manage.py pixel_recharge &

# Inicia o servidor Django/Daphne
daphne -b 0.0.0.0 -p 8000 core.asgi:application