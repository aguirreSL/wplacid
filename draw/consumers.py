from channels.generic.websocket import AsyncWebsocketConsumer
import json
import os
import redis.asyncio as aioredis

class DrawConsumer(AsyncWebsocketConsumer):
    async def get_redis(self):
        redis_url = os.environ.get("REDIS_URL", "redis://127.0.0.1:6379")
        return aioredis.from_url(redis_url, encoding="utf-8", decode_responses=True)
    async def connect(self):
        print("[DrawConsumer] connect called")
        self.room_name = "canvas"
        self.room_group_name = "draw_" + self.room_name
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()
        # Ao conectar, envie o grid salvo
        redis = await self.get_redis()
        grid = await redis.hgetall("pixel_grid")
        for key, color in grid.items():
            try:
                lat, lng = key.split(",")
                lat = float(lat)
                lng = float(lng)
            except (ValueError, TypeError):
                continue
            await self.send(text_data=json.dumps({"lat": lat, "lng": lng, "color": color}))

    async def disconnect(self, close_code):
        print("[DrawConsumer] disconnect called")
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        print(f"[DrawConsumer] receive called: {text_data}")
        data = json.loads(text_data)
        lat = data.get("lat")
        lng = data.get("lng")
        color = data.get("color", "#ff0000")
        if lat is None or lng is None or color is None:
            return
        # Validação extra para lat/lng
        try:
            lat = float(lat)
            lng = float(lng)
        except (TypeError, ValueError):
            return
        # Persistir no Redis
        redis = await self.get_redis()
        key = f"{lat},{lng}"
        if color == "transparent":
            await redis.hdel("pixel_grid", key)
        else:
            await redis.hset("pixel_grid", key, color)
        # Repassa para todos no grupo
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'draw_event',
                'lat': lat,
                'lng': lng,
                'color': color,
            }
        )

    async def draw_event(self, event):
        print(f"[DrawConsumer] draw_event called: {event}")
        await self.send(text_data=json.dumps({
            'lat': event.get('lat'),
            'lng': event.get('lng'),
            'color': event.get('color', '#ff0000'),
        }))
