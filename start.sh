#!/bin/bash

# One-time image grid drawing logic (BEFORE starting server)
if [ ! -f .drawing_done ]; then
  echo "🎨 Starting image grid drawing..."
  if [ -f "draw/static/draw/image_to_draw.jpg" ]; then
    python image_to_grid.py draw/static/draw/image_to_draw.jpg 20 output_grid.json
    if [ -f "output_grid.json" ]; then
      python draw_grid_on_map.py output_grid.json 319486 -110865 $REDIS_URL
      echo "✅ Image grid drawing completed!"
    else
      echo "❌ Failed to create grid JSON"
    fi
  else
    echo "❌ Image file not found: draw/static/draw/image_to_draw.jpg"
  fi
  touch .drawing_done
fi

# Inicia a recarga de pixels em background
python manage.py pixel_recharge &

# Inicia o servidor Django/Daphne
daphne -b 0.0.0.0 -p 8000 core.asgi:application