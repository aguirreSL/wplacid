# Script to draw an image grid over the map at a given pixel coordinate (bottom left)
import json
import sys
import redis
import os

def draw_grid_on_map(grid_path, start_x, start_y, redis_url=None, color_palette=None):
    if redis_url is None:
        redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    # Load grid from JSON
    with open(grid_path, 'r') as f:
        grid = json.load(f)
    # Connect to Redis
    r = redis.Redis.from_url(redis_url)
    # Default palette: use RGB tuples as hex
    def rgb_to_hex(rgb):
        return '#%02x%02x%02x' % rgb
    # Draw each pixel
    for row_idx, row in enumerate(grid):
        for col_idx, rgb in enumerate(row):
            x = start_x + col_idx
            y = start_y + row_idx
            color = rgb_to_hex(tuple(rgb))
            # Optionally map to palette
            if color_palette:
                color = min(color_palette, key=lambda c: sum((int(c[i:i+2],16)-v)**2 for i,v in zip((1,3,5),rgb)))
            key = f"pixel:{x}:{y}"
            r.hset(key, mapping={"color": color, "author": "script"})
    print(f"Grid drawn at bottom left ({start_x}, {start_y})")

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python draw_grid_on_map.py <grid_json_path> <start_x> <start_y> [redis_url]")
        sys.exit(1)
    grid_path = sys.argv[1]
    start_x = int(sys.argv[2])
    start_y = int(sys.argv[3])
    redis_url = sys.argv[4] if len(sys.argv) > 4 else os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    draw_grid_on_map(grid_path, start_x, start_y, redis_url)
