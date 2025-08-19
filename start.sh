#!/bin/bash


# Always clear drawn images before any conversion
# echo "🧹 Clearing all drawn images from grid..."
# python clear_drawn_images.py

# #One-time image conversion (BEFORE starting server)
# #if [ ! -f .image_converted ]; then
# #  echo "🖼️  Converting image_to_draw.jpg to grid pixels..."
#  # python image_to_grid.py
#   #touch .image_converted
# #fi

# # One-time CHUNKED image conversion (BEFORE starting server)
# if [ ! -f .image_chunked_converted ]; then
#   echo "🎨 Converting image_to_draw.jpg using CHUNKED processing (Railway-safe)..."
#   echo "📦 Processing in 100x100 pixel chunks to avoid memory issues"
#   python image_to_grid_chunked.py
#   touch .image_chunked_converted
# fi

# # Fix upside-down image (one-time)
# if [ ! -f .image_orientation_fixed ]; then
# #   echo "🔄 Fixing upside-down image orientation..."
# #   python clear_upside_down.py
#   echo "🎨 Redrawing image with correct orientation..."
#   python image_to_grid_chunked.py
#   touch .image_orientation_fixed
# fi

# python -c "import clear_drawn_images; clear_drawn_images.clear_image_area(319620, -110850, 800, 519)"

# Inicia a recarga de pixels em background
python manage.py pixel_recharge &

# Inicia o servidor Django/Daphne
daphne -b 0.0.0.0 -p 8000 core.asgi:application