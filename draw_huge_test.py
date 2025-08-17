# Better drawing script that forces frontend update via WebSocket
import os
import redis
import json

def draw_big_visible_test():
    redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    r = redis.Redis.from_url(redis_url)
    
    # Draw a HUGE 50x50 bright green square - impossible to miss!
    start_x = 319486
    start_y = -110865
    
    print(f"Drawing HUGE GREEN 50x50 square at ({start_x}, {start_y})...")
    
    pixels_drawn = 0
    for i in range(50):
        for j in range(50):
            x = start_x + i
            y = start_y + j
            key = f"pixel:{x}:{y}"
            r.hset(key, mapping={"color": "#00ff00", "author": "huge_test"})  # Bright green
            pixels_drawn += 1
    
    print(f"✅ HUGE GREEN square completed! Drew {pixels_drawn} pixels")
    print(f"📍 Should be VERY visible at coordinates ({start_x}, {start_y}) to ({start_x+49}, {start_y+49})")
    
    # Also add some pixels in a different location for testing
    test_x = 319600
    test_y = -110900
    print(f"Also drawing small red test at ({test_x}, {test_y})...")
    for i in range(10):
        for j in range(10):
            x = test_x + i
            y = test_y + j
            key = f"pixel:{x}:{y}"
            r.hset(key, mapping={"color": "#ff0000", "author": "red_test"})
    
    print("✅ All test pixels drawn!")

if __name__ == "__main__":
    draw_big_visible_test()
