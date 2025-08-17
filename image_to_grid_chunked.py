#!/usr/bin/env python3

import os
import redis
from PIL import Image
import json
import time

def image_to_grid_chunked():
    """Convert output_pixelart.jpg to grid pixels in smaller chunks to avoid memory issues"""
    
    # Load image
    image_path = "draw/static/draw/output_pixelart.jpg"
    if not os.path.exists(image_path):
        print(f"❌ Image not found: {image_path}")
        return
    
    print(f"🖼️  Loading image for CHUNKED conversion: {image_path}")
    img = Image.open(image_path)
    print(f"📏 Original image size: {img.size[0]}x{img.size[1]} pixels")
    
    # Use a reasonable size that won't crash Railway - 800x800 max
    max_size = 800
    if img.size[0] > max_size or img.size[1] > max_size:
        ratio = min(max_size / img.size[0], max_size / img.size[1])
        new_size = (int(img.size[0] * ratio), int(img.size[1] * ratio))
        img = img.resize(new_size, Image.Resampling.LANCZOS)
        print(f"📐 Resized to: {new_size[0]}x{new_size[1]} pixels (RAILWAY-SAFE)")
    
    # Convert to RGB if not already
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    # Position: to the RIGHT of the current drawing
    start_x = 319620  # To the right with gap
    start_y = -110850  # Same Y as original
    
    print(f"📍 CHUNKED position: ({start_x}, {start_y})")
    print(f"🎨 Will cover area: ({start_x}, {start_y}) to ({start_x + img.size[0]}, {start_y + img.size[1]})")
    
    # Connect to Redis
    redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    r = redis.Redis.from_url(redis_url)
    print(f"🔗 Connected to Redis")
    
    # Process image in chunks to avoid memory issues
    chunk_size = 100  # Process 100x100 pixel chunks at a time
    total_pixels = img.size[0] * img.size[1]
    drawn_count = 0
    
    print(f"🎨 Processing {total_pixels:,} pixels in {chunk_size}x{chunk_size} chunks...")
    
    for start_y_chunk in range(0, img.size[1], chunk_size):
        for start_x_chunk in range(0, img.size[0], chunk_size):
            
            # Define chunk boundaries
            end_x_chunk = min(start_x_chunk + chunk_size, img.size[0])
            end_y_chunk = min(start_y_chunk + chunk_size, img.size[1])
            
            chunk_pixels = []
            
            # Process pixels in this chunk
            for y in range(start_y_chunk, end_y_chunk):
                for x in range(start_x_chunk, end_x_chunk):
                    # Get pixel color
                    r_val, g_val, b_val = img.getpixel((x, y))
                    
                    # Skip very light/white pixels (background)
                    if r_val > 240 and g_val > 240 and b_val > 240:
                        continue
                    
                    # Convert to hex color
                    hex_color = f"#{r_val:02x}{g_val:02x}{b_val:02x}"
                    
                    # Calculate grid coordinates (FLIP Y to correct orientation)
                    grid_x = start_x + x
                    grid_y = start_y - y  # SUBTRACT y to flip the image vertically
                    
                    chunk_pixels.append({
                        "x": grid_x,
                        "y": grid_y, 
                        "color": hex_color
                    })
            
            # Draw this chunk to Redis
            if chunk_pixels:
                for pixel in chunk_pixels:
                    x, y, color = pixel["x"], pixel["y"], pixel["color"]
                    
                    # Method 1: pixel_grid hash (primary)
                    grid_key = f"{x},{y}"
                    r.hset("pixel_grid", grid_key, color)
                    r.hset("pixel_author", grid_key, "chunked_converter")
                    
                    # Method 2: individual keys (backup compatibility)
                    pixel_key = f"pixel:{x}:{y}"
                    r.hset(pixel_key, mapping={"color": color, "author": "chunked_converter"})
                    
                    drawn_count += 1
                
                print(f"   Chunk ({start_x_chunk:4d},{start_y_chunk:4d}) -> Drew {len(chunk_pixels):4d} pixels | Total: {drawn_count:6d}")
                
                # Small delay to prevent overwhelming Redis
                time.sleep(0.01)
    
    print(f"✅ Successfully drew {drawn_count:,} pixels in chunks!")
    print(f"🗺️  Image should be visible at coordinates:")
    print(f"   Top-left: ({start_x}, {start_y})")
    print(f"   Bottom-right: ({start_x + img.size[0] - 1}, {start_y - img.size[1] + 1})")
    print(f"   Size: {img.size[0]}x{img.size[1]} grid pixels (CORRECTED ORIENTATION)")
    
    # Save summary
    output_file = "image_pixels_chunked.json"
    with open(output_file, 'w') as f:
        json.dump({
            "image_path": image_path,
            "image_size": img.size,
            "start_position": [start_x, start_y],
            "pixel_count": drawn_count,
            "resolution": f"chunked_{img.size[0]}x{img.size[1]}",
            "processing_method": "chunk_based"
        }, f, indent=2)
    
    print(f"💾 Summary saved to: {output_file}")
    
    return drawn_count

if __name__ == "__main__":
    try:
        count = image_to_grid_chunked()
        if count and count > 0:
            print(f"\n🎉 SUCCESS! Converted image to {count:,} grid pixels using chunked processing!")
            print(f"🔍 Check the map around (319620, -110850) - to the RIGHT of original")
            print(f"📱 Use zoom level 17+ to see individual pixels clearly")
            print(f"✅ This version is Railway-safe and memory efficient!")
        else:
            print(f"\n❌ Failed to convert image or no pixels to draw")
    except Exception as e:
        print(f"\n💥 Error: {e}")
        import traceback
        traceback.print_exc()
