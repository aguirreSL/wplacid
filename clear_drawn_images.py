import os
import redis

def clear_image_area(start_x, start_y, width, height, author_tag=None):
    redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    r = redis.Redis.from_url(redis_url)
    cleared_count = 0
    debug_chunk = 5000
    for x in range(start_x, start_x + width):
        for y in range(start_y, start_y + height):
            grid_key = f"{x},{y}"
            # Check author if specified
            if author_tag:
                author = r.hget("pixel_author", grid_key)
                if author and (author.decode() if isinstance(author, bytes) else author) != author_tag:
                    continue
            pixel_cleared = False
            if r.hexists("pixel_grid", grid_key):
                r.hdel("pixel_grid", grid_key)
                r.hdel("pixel_author", grid_key)
                cleared_count += 1
                pixel_cleared = True
            pixel_key = f"pixel:{x}:{y}"
            if r.exists(pixel_key):
                r.delete(pixel_key)
                cleared_count += 1
                pixel_cleared = True
            if pixel_cleared and cleared_count % 1000 == 0:
                print(f"[DEBUG] Cleared pixel at ({x},{y}) | Total: {cleared_count}")
        if (x - start_x) % debug_chunk == 0 and (x - start_x) > 0:
            print(f"[DEBUG] Cleared up to x={x} ({cleared_count} pixels so far)")
    print(f"[DEBUG] Finished area ({start_x},{start_y}) to ({start_x+width-1},{start_y+height-1}) | Total cleared: {cleared_count}")
    return cleared_count

def main():
    # Small image
    print("🧹 Clearing small image...")
    small_start_x = 319500
    small_start_y = -110850
    small_width = 100
    small_height = 64
    cleared_small = clear_image_area(small_start_x, small_start_y, small_width, small_height)
    print(f"✅ Cleared {cleared_small} pixels from small image.")
    # Large/chunked image
    print("🧹 Clearing large/chunked image...")
    large_start_x = 319620
    large_start_y = -110850
    large_width = 800
    large_height = 519
    cleared_large = clear_image_area(large_start_x, large_start_y, large_width, large_height)
    print(f"✅ Cleared {cleared_large} pixels from large image.")
    print("🎯 Done!")

if __name__ == "__main__":
    main()
