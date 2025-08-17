#!/bin/bash

# One-time image grid drawing logic (BEFORE starting server)
if [ ! -f .drawing_done ]; then
  python image_to_grid.py draw/static/draw/image_to_draw.jpg 20 output_grid.json
  python draw_grid_on_map.py output_grid.json 319486 -110865 $REDIS_URL
  touch .drawing_done
fi

# Inicia a recarga de pixels em background
python manage.py pixel_recharge &

# Inicia o servidor Django/Daphne
daphne -b 0.0.0.0 -p 8000 core.asgi:application