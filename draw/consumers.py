from channels.generic.websocket import AsyncWebsocketConsumer
import json
import os
import redis.asyncio as aioredis

class DrawConsumer(AsyncWebsocketConsumer):
    async def send_pixel_update(self, event):
        nickname = event.get("nickname")
        pixels = event.get("pixels")
        max_pixels = event.get("max_pixels")
        # Só envia para o usuário correto
        user_nick = self.scope["session"].get("nickname") if "session" in self.scope else None
        if user_nick == nickname:
            await self.send(text_data=json.dumps({"pixels": pixels, "max_pixels": max_pixels}))
    async def get_redis(self):
        redis_url = os.environ.get("REDIS_URL", "redis://127.0.0.1:6379")
        return aioredis.from_url(redis_url, encoding="utf-8", decode_responses=True)
    async def connect(self):
        print("[DrawConsumer] connect called")
        self.room_name = "canvas"
        self.room_group_name = "draw_" + self.room_name
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()
        # Não carrega todos os pixels automaticamente - será carregado por região/zoom

    async def disconnect(self, close_code):
        print("[DrawConsumer] disconnect called")
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        print("[DrawConsumer] receive called! Mensagem recebida pelo WebSocket.")
        print(f"[DrawConsumer] receive called: {text_data}")
        data = json.loads(text_data)
        nickname = self.scope["session"].get("nickname") if "session" in self.scope else None
        redis = await self.get_redis()
        # Suporte para ação de consulta de pixels
        if data.get("action") == "get_pixels":
            if not nickname:
                await self.send(text_data=json.dumps({"error": "Usuário não logado."}))
                return
            user_key = f"user:{nickname}"
            pixels = await redis.hget(user_key, "pixels")
            await self.send(text_data=json.dumps({"pixels": int(pixels) if pixels else 1000}))
            return
        # Carrega pixels de uma região específica
        if data.get("action") == "load_region":
            bounds = data.get("bounds")
            if not bounds:
                await self.send(text_data=json.dumps({"error": "Bounds não fornecidos."}))
                return
            
            # bounds = {"north": lat, "south": lat, "east": lng, "west": lng}
            north = float(bounds.get("north", 0))
            south = float(bounds.get("south", 0))
            east = float(bounds.get("east", 0))
            west = float(bounds.get("west", 0))
            
            # Busca pixels na região
            grid = await redis.hgetall("pixel_grid")
            region_pixels = []
            
            for key, color in grid.items():
                try:
                    lat, lng = key.split(",")
                    lat, lng = float(lat), float(lng)
                    # Verifica se está dentro da região
                    if south <= lat <= north and west <= lng <= east:
                        region_pixels.append({"lat": lat, "lng": lng, "color": color})
                except (ValueError, TypeError):
                    continue
            
            # Envia pixels da região em lote
            await self.send(text_data=json.dumps({
                "action": "region_pixels",
                "pixels": region_pixels
            }))
            return
        # Consulta informações de um pixel
        if data.get("action") == "get_pixel_info":
            lat = data.get("lat")
            lng = data.get("lng")
            if lat is None or lng is None:
                await self.send(text_data=json.dumps({"error": "Coordenada inválida."}))
                return
            key = f"{lat},{lng}"
            color = await redis.hget("pixel_grid", key)
            author = await redis.hget(f"pixel_author", key)
            if color:
                await self.send(text_data=json.dumps({"lat": lat, "lng": lng, "color": color, "author": author}))
            else:
                await self.send(text_data=json.dumps({"lat": lat, "lng": lng, "not_painted": True}))
            return
        # Lógica de pintura múltipla
        pixels_to_paint = []
        if data.get("pixels") and isinstance(data["pixels"], list):
            pixels_to_paint = data["pixels"]
            color = data.get("color", "#ff0000")
        else:
            lat = data.get("lat")
            lng = data.get("lng")
            color = data.get("color", "#ff0000")
            if lat is not None and lng is not None:
                pixels_to_paint = [{"lat": lat, "lng": lng}]
        if not pixels_to_paint or not color or not nickname:
            return
        # Lógica de pixels
        user_key = f"user:{nickname}"
        pixels = await redis.hget(user_key, "pixels")
        max_pixels = await redis.hget(user_key, "max_pixels")
        max_pixels = int(max_pixels) if max_pixels else 1000
        if pixels is None:
            pixels = max_pixels
            await redis.hset(user_key, "pixels", max_pixels)
        else:
            pixels = int(pixels)
        # Recarga automática
        import time
        last_recharge = await redis.hget(user_key, "last_recharge")
        now = int(time.time())
        if last_recharge is None:
            last_recharge = 0
        else:
            last_recharge = int(last_recharge)
        # Calcula pixels a recarregar
        if pixels < max_pixels:
            elapsed = now - last_recharge
            recharge_count = min(4, elapsed // 15)
            if recharge_count > 0:
                pixels = min(max_pixels, pixels + recharge_count)
                await redis.hset(user_key, "pixels", pixels)
                await redis.hset(user_key, "last_recharge", last_recharge + recharge_count * 15)
        # Só permite pintar se tiver pixels suficientes
        if pixels < len(pixels_to_paint):
            await self.send(text_data=json.dumps({"error": "Sem pixels suficientes! Aguarde recarga."}))
            return
        # Persistir no Redis e consumir saldo proporcional
        painted_cells = []
        for px in pixels_to_paint:
            try:
                lat = float(px["lat"])
                lng = float(px["lng"])
            except (TypeError, ValueError, KeyError):
                continue
            key = f"{lat},{lng}"
            if color == "transparent":
                await redis.hdel("pixel_grid", key)
                await redis.hdel("pixel_author", key)
                painted_cells.append(key)
            else:
                await redis.hset("pixel_grid", key, color)
                await redis.hset("pixel_author", key, nickname)
                painted_cells.append(key)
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
        # Consome saldo apenas dos pixels realmente pintados
        await redis.hincrby(user_key, "pixels", -len(painted_cells))

    async def draw_event(self, event):
        print(f"[DrawConsumer] draw_event called: {event}")
        await self.send(text_data=json.dumps({
            'lat': event.get('lat'),
            'lng': event.get('lng'),
            'color': event.get('color', '#ff0000'),
        }))
