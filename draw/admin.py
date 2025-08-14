from django.contrib import admin
import asyncio
import os
import time
import redis.asyncio as aioredis

# Register your models here.
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
	list_display = ("username", "pixels", "max_pixels", "is_staff", "is_superuser")
	search_fields = ("username",)
	
	def save_model(self, request, obj, form, change):
		# Save to database first
		super().save_model(request, obj, form, change)
		
		# Then sync to Redis
		asyncio.run(self.sync_to_redis(obj))
	
	async def sync_to_redis(self, user_obj):
		"""Sync user pixel data from database to Redis"""
		try:
			redis_url = os.environ.get("REDIS_URL", "redis://127.0.0.1:6379")
			r = aioredis.from_url(redis_url, encoding="utf-8", decode_responses=True)
			
			user_key = f"user:{user_obj.username}"
			await r.hset(user_key, "pixels", user_obj.pixels)
			await r.hset(user_key, "max_pixels", user_obj.max_pixels)
			await r.hset(user_key, "last_recharge", int(time.time()))
			
			# Broadcast via Channels to update frontend in real-time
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
			
			print(f"[ADMIN] Synced {user_obj.username} pixels to Redis: {user_obj.pixels}/{user_obj.max_pixels}")
			
		except Exception as e:
			print(f"[ADMIN] Error syncing to Redis: {e}")
