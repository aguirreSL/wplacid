# Debug script to check exact coordinates and draw pixels in the right place
import os
import redis

def debug_and_draw():
    redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    r = redis.Redis.from_url(redis_url)
    
    print("🔍 Debug: Checking current region being loaded by frontend...")
    print("Frontend is loading region: (319476, -110862) to (319498, -110868)")
    
    # Draw pixels EXACTLY in the region the frontend is looking for
    for x in range(319476, 319499):  # Include end range
        for y in range(-110868, -110861):  # Include end range  
            key = f"pixel:{x}:{y}"
            r.hset(key, mapping={"color": "#00ff00", "author": "debug_exact"})  # Bright green
            print(f"Drew pixel at ({x}, {y})")
    
    print("✅ Drew pixels EXACTLY where frontend is looking!")
    print("Region covered: (319476, -110868) to (319498, -110861)")

if __name__ == "__main__":
    debug_and_draw()
