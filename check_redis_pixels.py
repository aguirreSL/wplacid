# Script to check if pixels exist in Redis and debug the frontend loading
import os
import redis

def check_redis_pixels():
    redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    r = redis.Redis.from_url(redis_url)
    
    print("🔍 Checking Redis for drawn pixels...")
    
    # Check for test pixels
    start_x = 319486
    start_y = -110865
    
    found_pixels = 0
    for i in range(5):
        for j in range(5):
            x = start_x + i
            y = start_y + j
            key = f"pixel:{x}:{y}"
            pixel_data = r.hgetall(key)
            if pixel_data:
                found_pixels += 1
                print(f"✅ Found pixel at ({x}, {y}): {pixel_data}")
            else:
                print(f"❌ No pixel found at ({x}, {y})")
    
    print(f"\n📊 Total pixels found: {found_pixels}/25")
    
    # Check all pixel keys in Redis
    all_pixel_keys = r.keys("pixel:*")
    print(f"🗃️ Total pixel keys in Redis: {len(all_pixel_keys)}")
    
    if len(all_pixel_keys) > 0:
        print("📋 Sample pixel keys:")
        for key in all_pixel_keys[:10]:  # Show first 10
            key_str = key.decode() if isinstance(key, bytes) else key
            pixel_data = r.hgetall(key)
            print(f"  {key_str}: {pixel_data}")

if __name__ == "__main__":
    check_redis_pixels()
