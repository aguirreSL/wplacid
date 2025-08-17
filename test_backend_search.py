#!/usr/bin/env python3

import os
import redis
import json

def test_backend_search_logic():
    """Test the exact same logic the backend uses to search for pixels"""
    redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    r = redis.Redis.from_url(redis_url)
    
    print("🧪 Testing backend search logic...")
    
    # First, add some test pixels using both methods
    test_pixels = [
        (319500, -110850, "#ff0000", "test1"),
        (319501, -110851, "#00ff00", "test2"), 
        (319502, -110852, "#0000ff", "test3"),
        (320000, -110800, "#ffff00", "test4"),
    ]
    
    print(f"📍 Adding {len(test_pixels)} test pixels...")
    for x, y, color, author in test_pixels:
        # Method 1: pixel_grid hash (new system)
        grid_key = f"{x},{y}"
        r.hset("pixel_grid", grid_key, color)
        r.hset("pixel_author", grid_key, author)
        
        # Method 2: individual keys (old system) 
        pixel_key = f"pixel:{x}:{y}"
        r.hset(pixel_key, mapping={"color": color, "author": author})
        print(f"  Added pixel at ({x}, {y}) = {color}")
    
    # Now simulate the backend search exactly
    print(f"\n🔍 Simulating backend search...")
    
    # These are typical bounds from frontend console
    bounds = {
        "north_x": 318401,
        "north_y": -110449, 
        "south_x": 321252,
        "south_y": -111237
    }
    
    print(f"Frontend bounds: {bounds}")
    
    # Backend logic from consumers.py
    north_x = int(bounds.get("north_x", 0))
    north_y = int(bounds.get("north_y", 0))
    south_x = int(bounds.get("south_x", 0))
    south_y = int(bounds.get("south_y", 0))
    
    # Garante que min <= max para cada eixo
    min_x, max_x = min(north_x, south_x), max(north_x, south_x)
    min_y, max_y = min(north_y, south_y), max(north_y, south_y)
    
    print(f"Search region: ({min_x}, {min_y}) to ({max_x}, {max_y})")
    
    # Busca pixels na região usando coordenadas inteiras
    grid = r.hgetall("pixel_grid")
    print(f"Total pixels in Redis: {len(grid)}")
    
    region_pixels = []
    
    for key, color in grid.items():
        key_str = key.decode() if isinstance(key, bytes) else key
        color_str = color.decode() if isinstance(color, bytes) else color
        
        try:
            # Tenta primeiro formato novo (x,y) depois antigo (lat,lng)
            if "," in key_str:
                parts = key_str.split(",")
                if len(parts) == 2:
                    # Detecta se é coordenada inteira ou decimal
                    if "." in parts[0] or "." in parts[1]:
                        print(f"  Skipping decimal coordinate: {key_str}")
                        continue
                    else:
                        # Formato novo: x,y
                        grid_x, grid_y = int(parts[0]), int(parts[1])
                        print(f"  Checking pixel ({grid_x}, {grid_y}) = {color_str}")
                        
                        # Verifica se está dentro da região
                        if min_x <= grid_x <= max_x and min_y <= grid_y <= max_y:
                            print(f"    ✅ FOUND IN REGION: ({grid_x}, {grid_y}) = {color_str}")
                            region_pixels.append({
                                "x": grid_x, 
                                "y": grid_y, 
                                "color": color_str
                            })
                        else:
                            print(f"    ❌ Outside region: ({grid_x}, {grid_y})")
                            print(f"       X: {grid_x} not in [{min_x}, {max_x}]? {not (min_x <= grid_x <= max_x)}")
                            print(f"       Y: {grid_y} not in [{min_y}, {max_y}]? {not (min_y <= grid_y <= max_y)}")
        except (ValueError, TypeError) as e:
            print(f"  Error parsing {key_str}: {e}")
            continue
    
    print(f"\n🎯 Backend would return {len(region_pixels)} pixels:")
    for pixel in region_pixels:
        print(f"  ({pixel['x']}, {pixel['y']}) = {pixel['color']}")
    
    # Simulate the complete WebSocket response
    response = {
        "action": "region_pixels",
        "pixels": region_pixels
    }
    
    print(f"\n📡 WebSocket response would be:")
    print(json.dumps(response, indent=2))
    
    return len(region_pixels) > 0

if __name__ == "__main__":
    found_any = test_backend_search_logic()
    if found_any:
        print(f"\n✅ SUCCESS: Backend search logic would find pixels!")
    else:
        print(f"\n❌ ISSUE: Backend search logic found no pixels in the region!")
        print(f"   This explains why frontend gets empty arrays.")
