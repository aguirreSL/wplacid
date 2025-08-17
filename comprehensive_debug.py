#!/usr/bin/env python3

import os
import redis

def comprehensive_debug():
    """Comprehensive debugging to find the pixel visibility issue"""
    redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    r = redis.Redis.from_url(redis_url)
    
    print("🔍 COMPREHENSIVE PIXEL DEBUG")
    print("=" * 50)
    
    # Constants matching frontend and backend
    PIXEL_SIZE_DEGREES = 20 / 111000  # ~0.00018018018
    
    def lat_lng_to_grid(lat, lng):
        """Backend conversion logic"""
        grid_x = round(lng / PIXEL_SIZE_DEGREES)
        grid_y = round(lat / PIXEL_SIZE_DEGREES)
        return grid_x, grid_y
    
    def grid_to_lat_lng(grid_x, grid_y):
        """Backend conversion logic"""
        lat = grid_y * PIXEL_SIZE_DEGREES
        lng = grid_x * PIXEL_SIZE_DEGREES
        return lat, lng
    
    # Mauritius coordinates (where the map focuses)
    mauritius_lat = -20.348404
    mauritius_lng = 57.552152
    
    print(f"🏝️  Mauritius coordinates: ({mauritius_lat}, {mauritius_lng})")
    maurit_grid_x, maurit_grid_y = lat_lng_to_grid(mauritius_lat, mauritius_lng)
    print(f"🏝️  Mauritius in grid: ({maurit_grid_x}, {maurit_grid_y})")
    
    # Simulate frontend bounds calculation for the visible area
    # When zoomed to level 12 on Mauritius, what region does frontend load?
    print(f"\n📱 Simulating frontend region calculation...")
    
    # Let's estimate a typical viewport around Mauritius
    # Frontend gets bounds.getNorth(), bounds.getSouth(), etc.
    viewport_size = 0.1  # degrees roughly
    north = mauritius_lat + viewport_size/2
    south = mauritius_lat - viewport_size/2  
    west = mauritius_lng - viewport_size/2
    east = mauritius_lng + viewport_size/2
    
    print(f"🗺️  Estimated viewport bounds:")
    print(f"    North: {north}, South: {south}")
    print(f"    West: {west}, East: {east}")
    
    # Convert to grid coordinates like frontend does
    northWestGrid_x, northWestGrid_y = lat_lng_to_grid(north, west)
    southEastGrid_x, southEastGrid_y = lat_lng_to_grid(south, east)
    
    print(f"🔢 Grid bounds (frontend logic):")
    print(f"    NorthWest: ({northWestGrid_x}, {northWestGrid_y})")
    print(f"    SouthEast: ({southEastGrid_x}, {southEastGrid_y})")
    
    # Ensure min/max order like backend does
    min_x, max_x = min(northWestGrid_x, southEastGrid_x), max(northWestGrid_x, southEastGrid_x)
    min_y, max_y = min(northWestGrid_y, southEastGrid_y), max(northWestGrid_y, southEastGrid_y)
    
    print(f"🎯 Region to search: ({min_x}, {min_y}) to ({max_x}, {max_y})")
    print(f"    Width: {max_x - min_x + 1} pixels")
    print(f"    Height: {max_y - min_y + 1} pixels")
    
    # Draw pixels in this region using both storage methods
    print(f"\n🎨 Drawing test pixels in calculated region...")
    
    drawn_count = 0
    # Draw a visible pattern - cross shape in center of region
    center_x = (min_x + max_x) // 2
    center_y = (min_y + max_y) // 2
    
    # Draw horizontal line
    for x in range(center_x - 10, center_x + 11):
        y = center_y
        # Method 1: pixel_grid hash
        grid_key = f"{x},{y}"
        r.hset("pixel_grid", grid_key, "#00ff00")  # Green
        r.hset("pixel_author", grid_key, "comprehensive_debug")
        
        # Method 2: individual keys  
        pixel_key = f"pixel:{x}:{y}"
        r.hset(pixel_key, mapping={"color": "#00ff00", "author": "comprehensive_debug"})
        drawn_count += 1
    
    # Draw vertical line  
    for y in range(center_y - 10, center_y + 11):
        x = center_x
        # Method 1: pixel_grid hash
        grid_key = f"{x},{y}"
        r.hset("pixel_grid", grid_key, "#ff0000")  # Red
        r.hset("pixel_author", grid_key, "comprehensive_debug")
        
        # Method 2: individual keys
        pixel_key = f"pixel:{x}:{y}"
        r.hset(pixel_key, mapping={"color": "#ff0000", "author": "comprehensive_debug"})
        drawn_count += 1
    
    print(f"✅ Drew {drawn_count} pixels forming a cross at ({center_x}, {center_y})")
    
    # Also draw some pixels in the actual frontend console region
    print(f"\n📺 Drawing in actual frontend console region...")
    console_drawn = 0
    
    # From console: (318401, -110449) to (321252, -111237)
    console_center_x = (318401 + 321252) // 2  # 319826
    console_center_y = (-110449 + -111237) // 2  # -110843
    
    for x in range(console_center_x - 5, console_center_x + 6):
        for y in range(console_center_y - 5, console_center_y + 6):
            grid_key = f"{x},{y}"
            r.hset("pixel_grid", grid_key, "#ffff00")  # Yellow
            r.hset("pixel_author", grid_key, "console_debug")
            
            pixel_key = f"pixel:{x}:{y}"
            r.hset(pixel_key, mapping={"color": "#ffff00", "author": "console_debug"})
            console_drawn += 1
    
    print(f"🟡 Drew {console_drawn} YELLOW pixels in console region at ({console_center_x}, {console_center_y})")
    
    print(f"\n🎯 Total pixels drawn: {drawn_count + console_drawn}")
    print(f"✅ Pixels should now be visible if coordinate conversion is working!")

if __name__ == "__main__":
    comprehensive_debug()
