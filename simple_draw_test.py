# Simple script to test drawing pixels directly to Redis
import os
import redis

def test_draw():
    redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    r = redis.Redis.from_url(redis_url)
    
    # Draw a simple 5x5 red square at the coordinates
    start_x = 319486
    start_y = -110865
    
    print(f"Drawing test pixels at ({start_x}, {start_y})...")
    
    for i in range(5):
        for j in range(5):
            x = start_x + i
            y = start_y + j
            key = f"pixel:{x}:{y}"
            r.hset(key, mapping={"color": "#ff0000", "author": "test_script"})
            print(f"Drew pixel at ({x}, {y})")
    
    print("✅ Test drawing completed!")

if __name__ == "__main__":
    test_draw()
