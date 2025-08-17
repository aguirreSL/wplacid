#!/usr/bin/env python3

import os
import redis

def clear_chunked_image():
    """Clear the upside-down chunked image from Redis"""
    
    redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    r = redis.Redis.from_url(redis_url)
    
    print("🧹 Clearing upside-down chunked image...")
    
    # Area where the chunked image was drawn (upside down)
    start_x = 319620
    start_y = -110850
    
    # Estimated size of the chunked image (max 800x800, but likely smaller)
    # Let's clear a larger area to be sure
    width = 600  # estimated width
    height = 400  # estimated height
    
    cleared_count = 0
    
    # Clear pixels in the estimated area
    for x in range(start_x, start_x + width):
        for y in range(start_y, start_y + height):
            # Method 1: pixel_grid hash
            grid_key = f"{x},{y}"
            if r.hexists("pixel_grid", grid_key):
                # Check if it's from chunked_converter
                author = r.hget("pixel_author", grid_key)
                if author and (author.decode() if isinstance(author, bytes) else author) == "chunked_converter":
                    r.hdel("pixel_grid", grid_key)
                    r.hdel("pixel_author", grid_key)
                    cleared_count += 1
            
            # Method 2: individual keys
            pixel_key = f"pixel:{x}:{y}"
            if r.exists(pixel_key):
                pixel_data = r.hgetall(pixel_key)
                author = pixel_data.get(b'author', pixel_data.get('author', ''))
                if isinstance(author, bytes):
                    author = author.decode()
                if author == "chunked_converter":
                    r.delete(pixel_key)
                    cleared_count += 1
    
    print(f"✅ Cleared {cleared_count} upside-down pixels!")
    return cleared_count

if __name__ == "__main__":
    clear_chunked_image()
