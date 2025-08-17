#!/usr/bin/env python3

import os
import redis
from PIL import Image
import json

def image_to_grid():
    """Convert image_to_draw.jpg to grid pixels and draw on map"""
    
    # Load image
    image_path = "draw/static/draw/image_to_draw.jpg"
    if not os.path.exists(image_path):
        print(f"❌ Image not found: {image_path}")
        return
    
    print(f"🖼️  Loading image: {image_path}")
    img = Image.open(image_path)
    print(f"📏 Original image size: {img.size[0]}x{img.size[1]} pixels")
    
    # Resize image to reasonable grid size (max 100x100 pixels to avoid overload)
    max_size = 100
    if img.size[0] > max_size or img.size[1] > max_size:
        ratio = min(max_size / img.size[0], max_size / img.size[1])
        new_size = (int(img.size[0] * ratio), int(img.size[1] * ratio))
        img = img.resize(new_size, Image.Resampling.LANCZOS)
        print(f"📐 Resized to: {new_size[0]}x{new_size[1]} pixels")
    
    # Convert to RGB if not already
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    # Define starting position (where we know pixels are visible)
    # Using the area where our test was successful
    start_x = 319500  # Center of our successful test area
    start_y = -110850
    
    print(f"📍 Starting position: ({start_x}, {start_y})")
    print(f"🎨 Will cover area: ({start_x}, {start_y}) to ({start_x + img.size[0]}, {start_y + img.size[1]})")
    
    # Connect to Redis
    redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    r = redis.Redis.from_url(redis_url)
    
    print(f"🔗 Connected to Redis")
    
    # Convert image to pixel grid
    pixels_to_draw = []
    total_pixels = img.size[0] * img.size[1]
    drawn_count = 0
    
    print(f"🎨 Converting {total_pixels} image pixels to grid...")
    
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            # Get pixel color
            r_val, g_val, b_val = img.getpixel((x, y))
            
            # Skip very light/white pixels (background)
            if r_val > 240 and g_val > 240 and b_val > 240:
                continue
            
            # Convert to hex color
            hex_color = f"#{r_val:02x}{g_val:02x}{b_val:02x}"
            
            # Calculate grid coordinates
            grid_x = start_x + x
            grid_y = start_y + y
            
            # Store pixel data
            pixels_to_draw.append({
                "x": grid_x,
                "y": grid_y, 
                "color": hex_color
            })
            
            drawn_count += 1
    
    print(f"📊 Image analysis complete:")
    print(f"   Total image pixels: {total_pixels}")
    print(f"   Non-white pixels to draw: {drawn_count}")
    print(f"   Skipped white pixels: {total_pixels - drawn_count}")
    
    if drawn_count == 0:
        print("❌ No pixels to draw (image might be all white)")
        return
    
    # Draw pixels to Redis using both storage methods
    print(f"🎨 Drawing {drawn_count} pixels to Redis...")
    
    for i, pixel in enumerate(pixels_to_draw):
        x, y, color = pixel["x"], pixel["y"], pixel["color"]
        
        # Method 1: pixel_grid hash (primary)
        grid_key = f"{x},{y}"
        r.hset("pixel_grid", grid_key, color)
        r.hset("pixel_author", grid_key, "image_converter")
        
        # Method 2: individual keys (backup compatibility)
        pixel_key = f"pixel:{x}:{y}"
        r.hset(pixel_key, mapping={"color": color, "author": "image_converter"})
        
        # Progress update every 100 pixels
        if (i + 1) % 100 == 0:
            print(f"   Progress: {i + 1}/{drawn_count} pixels ({((i + 1)/drawn_count)*100:.1f}%)")
    
    print(f"✅ Successfully drew {drawn_count} pixels!")
    print(f"🗺️  Image should be visible at coordinates:")
    print(f"   Top-left: ({start_x}, {start_y})")
    print(f"   Bottom-right: ({start_x + img.size[0] - 1}, {start_y + img.size[1] - 1})")
    print(f"   Size: {img.size[0]}x{img.size[1]} grid pixels")
    
    # Save pixel data to JSON for reference
    output_file = "image_pixels.json"
    with open(output_file, 'w') as f:
        json.dump({
            "image_path": image_path,
            "image_size": img.size,
            "start_position": [start_x, start_y],
            "pixel_count": drawn_count,
            "pixels": pixels_to_draw
        }, f, indent=2)
    
    print(f"💾 Pixel data saved to: {output_file}")
    
    return drawn_count

if __name__ == "__main__":
    try:
        count = image_to_grid()
        if count and count > 0:
            print(f"\n🎉 SUCCESS! Converted image to {count} grid pixels!")
            print(f"🔍 Check the map in the area around (319500, -110850)")
            print(f"📱 Use zoom level 17+ to see individual pixels clearly")
        else:
            print(f"\n❌ Failed to convert image or no pixels to draw")
    except Exception as e:
        print(f"\n💥 Error: {e}")
        import traceback
        traceback.print_exc()
