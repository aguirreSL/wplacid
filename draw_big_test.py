# Draw a bigger, more visible test pattern
import os
import redis

def draw_big_test():
    redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    r = redis.Redis.from_url(redis_url)
    
    # Draw a 20x20 bright yellow square - very visible!
    start_x = 319486
    start_y = -110865
    
    print(f"Drawing BIG YELLOW 20x20 square at ({start_x}, {start_y})...")
    
    for i in range(20):
        for j in range(20):
            x = start_x + i
            y = start_y + j
            key = f"pixel:{x}:{y}"
            r.hset(key, mapping={"color": "#ffff00", "author": "big_test"})  # Bright yellow
    
    print("✅ BIG YELLOW square completed!")
    print(f"📍 Look at coordinates ({start_x}, {start_y}) to ({start_x+19}, {start_y+19})")

if __name__ == "__main__":
    draw_big_test()
