#!/usr/bin/env python3

import os
import redis
from PIL import Image
import json

def image_to_grid_high_res():
    """Convert image_to_draw.jpg to high resolution grid pixels (max_size/4)"""
    
    # Load image
    image_path = "draw/static/draw/image_to_draw.jpg"
    if not os.path.exists(image_path):
        print(f"❌ Image not found: {image_path}")
        return
    
    print(f"🖼️  Loading image for FULL RESOLUTION conversion: {image_path}")
    img = Image.open(image_path)
    print(f"📏 Original image size: {img.size[0]}x{img.size[1]} pixels")
    
    # FULL RESOLUTION: Use original size without resizing!
    print(f"🔥 Using FULL RESOLUTION: {img.size[0]}x{img.size[1]} pixels (NO RESIZE)")
    print(f"⚠️  This will create {img.size[0] * img.size[1]:,} grid pixels!")
    
    # Convert to RGB if not already
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    # Position: to the RIGHT of the current drawing
    # Current drawing is at (319500, -110850) with size ~100x65
    # New position: start at x = 319500 + 100 + 20 (gap) = 319620
    start_x = 319620  # To the right with gap
    start_y = -110850  # Same Y as original
    
    print(f"📍 FULL RES position: ({start_x}, {start_y})")
    print(f"🎨 Will cover MASSIVE area: ({start_x}, {start_y}) to ({start_x + img.size[0]}, {start_y + img.size[1]})")
    print(f"📐 Grid dimensions: {img.size[0]}x{img.size[1]} = {img.size[0] * img.size[1]:,} total pixels")
    
    # Connect to Redis
    redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    r = redis.Redis.from_url(redis_url)
    
    print(f"🔗 Connected to Redis")
    
    # Convert image to pixel grid
    pixels_to_draw = []
    total_pixels = img.size[0] * img.size[1]
    drawn_count = 0
    
    print(f"🎨 Converting {total_pixels:,} FULL RESOLUTION image pixels to grid...")
    print(f"⚠️  This is a MASSIVE conversion - please be patient!")
    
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
    
    print(f"📊 HIGH RES image analysis complete:")
    print(f"   Total image pixels: {total_pixels}")
    print(f"   Non-white pixels to draw: {drawn_count}")
    print(f"   Skipped white pixels: {total_pixels - drawn_count}")
    
    if drawn_count == 0:
        print("❌ No pixels to draw (image might be all white)")
        return
    
    # Draw pixels to Redis using both storage methods
    print(f"🎨 Drawing {drawn_count} HIGH RES pixels to Redis...")
    
    for i, pixel in enumerate(pixels_to_draw):
        x, y, color = pixel["x"], pixel["y"], pixel["color"]
        
        # Method 1: pixel_grid hash (primary)
        grid_key = f"{x},{y}"
        r.hset("pixel_grid", grid_key, color)
        r.hset("pixel_author", grid_key, "high_res_converter")
        
        # Method 2: individual keys (backup compatibility)
        pixel_key = f"pixel:{x}:{y}"
        r.hset(pixel_key, mapping={"color": color, "author": "high_res_converter"})
        
        # Progress update every 10000 pixels (less frequent for MASSIVE image)
        if (i + 1) % 10000 == 0:
            print(f"   Progress: {i + 1:,}/{drawn_count:,} pixels ({((i + 1)/drawn_count)*100:.1f}%)")
    
    print(f"✅ Successfully drew {drawn_count:,} FULL RESOLUTION pixels!")
    print(f"🗺️  MASSIVE image should be visible at coordinates:")
    print(f"   Top-left: ({start_x}, {start_y})")
    print(f"   Bottom-right: ({start_x + img.size[0] - 1}, {start_y + img.size[1] - 1})")
    print(f"   Size: {img.size[0]}x{img.size[1]} grid pixels (ORIGINAL RESOLUTION!)")
    print(f"🔥 This covers {img.size[0]}x{img.size[1]} = {img.size[0] * img.size[1]:,} grid coordinates!")
    
    # Save pixel data to JSON for reference
    output_file = "image_pixels_high_res.json"
    with open(output_file, 'w') as f:
        json.dump({
            "image_path": image_path,
            "image_size": img.size,
            "start_position": [start_x, start_y],
            "pixel_count": drawn_count,
            "resolution": "full_resolution_3024x1964",
            "pixels": pixels_to_draw
        }, f, indent=2)
    
    print(f"💾 HIGH RES pixel data saved to: {output_file}")
    
    return drawn_count

if __name__ == "__main__":
    try:
        count = image_to_grid_high_res()
        if count and count > 0:
            print(f"\n🎉 SUCCESS! Converted image to {count:,} FULL RESOLUTION grid pixels!")
            print(f"🔍 Check the map around (319620, -110850) - to the RIGHT of original")
            print(f"📱 Use zoom level 17+ to see individual pixels clearly") 
            print(f"🔥 This is the COMPLETE 3024x1964 image - MASSIVE!")
            print(f"🗺️  Total area: 3024x1964 = {3024*1964:,} grid coordinates")
        else:
            print(f"\n❌ Failed to convert image or no pixels to draw")
    except Exception as e:
        print(f"\n💥 Error: {e}")
        import traceback
        traceback.print_exc()
