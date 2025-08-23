from django.contrib.auth.models import AbstractUser
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
import asyncio
import os
import time
import threading
import redis.asyncio as aioredis

class CustomUnicodeUsernameValidator(UnicodeUsernameValidator):
    """Custom username validator that allows spaces"""
    regex = r'^[\w\s.@+-]+\Z'
    message = 'Enter a valid username. This value may contain only letters, numbers, spaces, and @/./+/-/_ characters.'

class CustomUser(AbstractUser):
    # Override username field to allow spaces
    username = models.CharField(
        max_length=150,
        unique=True,
        validators=[CustomUnicodeUsernameValidator()],
        error_messages={
            'unique': "A user with that username already exists.",
        },
    )
    pixels = models.IntegerField(default=1000)
    max_pixels = models.IntegerField(default=1000)

@receiver(post_save, sender=CustomUser)
def sync_user_to_redis(sender, instance, **kwargs):
	"""Automatically sync user pixel changes from database to Redis"""
	# Run async code in a separate thread to avoid sync/async issues
	def run_async():
		try:
			loop = asyncio.new_event_loop()
			asyncio.set_event_loop(loop)
			loop.run_until_complete(update_redis_pixels(instance))
			loop.close()
		except Exception as e:
			print(f"[SIGNAL] Error in thread: {e}")
	
	thread = threading.Thread(target=run_async)
	thread.daemon = True
	thread.start()

async def update_redis_pixels(user_obj):
	"""Update user pixels in Redis when database changes"""
	try:
		redis_url = os.environ.get("REDIS_URL", "redis://127.0.0.1:6379")
		r = aioredis.from_url(redis_url, encoding="utf-8", decode_responses=True)
		
		user_key = f"user:{user_obj.username}"
		await r.hset(user_key, "pixels", user_obj.pixels)
		await r.hset(user_key, "max_pixels", user_obj.max_pixels)
		await r.hset(user_key, "last_recharge", int(time.time()))
		
		# Broadcast via Channels to update frontend in real-time
		try:
			from channels.layers import get_channel_layer
			channel_layer = get_channel_layer()
			await channel_layer.group_send(
				"draw_canvas",
				{
					"type": "send_pixel_update",
					"nickname": user_obj.username,
					"pixels": user_obj.pixels,
					"max_pixels": user_obj.max_pixels
				}
			)
		except Exception as e:
			print(f"[SIGNAL] Error broadcasting to WebSocket: {e}")
		
		print(f"[SIGNAL] Synced {user_obj.username} pixels to Redis: {user_obj.pixels}/{user_obj.max_pixels}")
		
	except Exception as e:
		print(f"[SIGNAL] Error syncing to Redis: {e}")


# Favorite pixel model
class FavoritePixel(models.Model):
	user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='favorite_pixels')
	x = models.IntegerField()
	y = models.IntegerField()
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		unique_together = ('user', 'x', 'y')
