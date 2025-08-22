from channels.generic.websocket import AsyncWebsocketConsumer
import json
import os
import redis.asyncio as aioredis

class DrawConsumer(AsyncWebsocketConsumer):
    # Sistema de coordenadas inteiras do grid
    # Cada pixel tem 20 metros de lado
    # Conversão: 1 grau ≈ 111km = 111000m
    # Delta por pixel = 20m / 111000m ≈ 0.00018 graus
    PIXEL_SIZE_DEGREES = 20 / 111000
    
    def lat_lng_to_grid(self, lat, lng):
        """Converte lat/lng para coordenadas inteiras do grid"""
        grid_x = round(lng / self.PIXEL_SIZE_DEGREES)
        grid_y = round(lat / self.PIXEL_SIZE_DEGREES)
        return grid_x, grid_y
    
    def grid_to_lat_lng(self, grid_x, grid_y):
        """Converte coordenadas inteiras do grid para lat/lng"""
        lat = grid_y * self.PIXEL_SIZE_DEGREES
        lng = grid_x * self.PIXEL_SIZE_DEGREES
        return lat, lng
    
    def grid_key(self, grid_x, grid_y):
        """Cria chave do Redis para coordenadas do grid"""
        return f"{grid_x},{grid_y}"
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
    # print(f"[DrawConsumer] connect called: channel_name={self.channel_name}")
        self.room_name = "canvas"
        self.room_group_name = "draw_" + self.room_name
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()
        # Não carrega todos os pixels automaticamente - será carregado por região/zoom

    async def disconnect(self, close_code):
    # print(f"[DrawConsumer] disconnect called: channel_name={self.channel_name}, close_code={close_code}")
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
    # print("[DrawConsumer] receive called! Mensagem recebida pelo WebSocket.")
    # print(f"[DrawConsumer] receive called: {text_data}")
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
            # print(f"[DrawConsumer] get_pixels: nickname={nickname}, pixels={pixels}")
            await self.send(text_data=json.dumps({"pixels": int(pixels) if pixels else 1000}))
            return
        # Carrega pixels de uma região específica
        if data.get("action") == "load_region":
            bounds = data.get("bounds")
            if not bounds:
                await self.send(text_data=json.dumps({"error": "Bounds não fornecidos."}))
                return
            
            # Suporte tanto para formato antigo (lat/lng) quanto novo (coordenadas inteiras)
            if "north_x" in bounds and "north_y" in bounds:
                # Novo formato: coordenadas inteiras
                north_x = int(bounds.get("north_x", 0))
                north_y = int(bounds.get("north_y", 0))
                south_x = int(bounds.get("south_x", 0))
                south_y = int(bounds.get("south_y", 0))
                
                # Garante que min <= max para cada eixo
                min_x, max_x = min(north_x, south_x), max(north_x, south_x)
                min_y, max_y = min(north_y, south_y), max(north_y, south_y)
            else:
                # Formato antigo: converte lat/lng para coordenadas inteiras
                north = float(bounds.get("north", 0))
                south = float(bounds.get("south", 0))
                east = float(bounds.get("east", 0))
                west = float(bounds.get("west", 0))
                
                north_x, north_y = self.lat_lng_to_grid(north, west)
                south_x, south_y = self.lat_lng_to_grid(south, east)
                min_x, max_x = min(north_x, south_x), max(north_x, south_x)
                min_y, max_y = min(north_y, south_y), max(north_y, south_y)
            
            # Busca pixels na região usando coordenadas inteiras
            grid = await redis.hgetall("pixel_grid")
            # print(f"[DrawConsumer] load_region: bounds={bounds}, grid_keys={list(grid.keys())}")
            region_pixels = []
            
            for key, color in grid.items():
                try:
                    # Tenta primeiro formato novo (x,y) depois antigo (lat,lng)
                    if "," in key:
                        parts = key.split(",")
                        if len(parts) == 2:
                            # Detecta se é coordenada inteira ou decimal
                            if "." in parts[0] or "." in parts[1]:
                                # Formato antigo: lat,lng
                                lat, lng = float(parts[0]), float(parts[1])
                                grid_x, grid_y = self.lat_lng_to_grid(lat, lng)
                            else:
                                # Formato novo: x,y
                                grid_x, grid_y = int(parts[0]), int(parts[1])
                                lat, lng = self.grid_to_lat_lng(grid_x, grid_y)
                            
                            # Verifica se está dentro da região
                            if min_x <= grid_x <= max_x and min_y <= grid_y <= max_y:
                                region_pixels.append({
                                    "x": grid_x, 
                                    "y": grid_y, 
                                    "lat": lat, 
                                    "lng": lng, 
                                    "color": color
                                })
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
            # Suporte tanto para formato antigo (lat/lng) quanto novo (x/y)
            if "x" in data and "y" in data:
                # Novo formato: coordenadas inteiras
                grid_x = int(data.get("x"))
                grid_y = int(data.get("y"))
                key = self.grid_key(grid_x, grid_y)
                lat, lng = self.grid_to_lat_lng(grid_x, grid_y)
            elif "lat" in data and "lng" in data:
                # Formato antigo: lat/lng
                lat = data.get("lat")
                lng = data.get("lng")
                grid_x, grid_y = self.lat_lng_to_grid(lat, lng)
                key = f"{lat},{lng}"  # Mantém compatibilidade com formato antigo
            else:
                await self.send(text_data=json.dumps({"error": "Coordenada inválida."}))
                return
            
            color = await redis.hget("pixel_grid", key)
            author = await redis.hget(f"pixel_author", key)
            # print(f"[DrawConsumer] get_pixel_info: key={key}, color={color}, author={author}")
            
            response_data = {
                "x": grid_x,
                "y": grid_y,
                "lat": lat,
                "lng": lng
            }
            
            if color:
                response_data.update({"color": color, "author": author})
            else:
                response_data["not_painted"] = True
                
            await self.send(text_data=json.dumps(response_data))
            return
        # Lógica de pintura múltipla
        pixels_to_paint = []
        color = None
        if data.get("pixels") and isinstance(data["pixels"], list):
            pixels_to_paint = data["pixels"]
            # Se cada pixel tem cor individual, ignora o campo color global
        else:
            # Suporte tanto para formato antigo (lat/lng) quanto novo (x/y)
            if "x" in data and "y" in data:
                grid_x = int(data.get("x"))
                grid_y = int(data.get("y"))
                pixels_to_paint = [{"x": grid_x, "y": grid_y, "color": data.get("color", "#ff0000") }]
            elif "lat" in data and "lng" in data:
                lat = data.get("lat")
                lng = data.get("lng")
                pixels_to_paint = [{"lat": lat, "lng": lng, "color": data.get("color", "#ff0000") }]
            color = data.get("color", "#ff0000")
        if not pixels_to_paint or not nickname:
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
            recharge_count = min(4, elapsed // 30)
            if recharge_count > 0:
                pixels = min(max_pixels, pixels + recharge_count)
                await redis.hset(user_key, "pixels", pixels)
                await redis.hset(user_key, "last_recharge", last_recharge + recharge_count * 30)
        # Só permite pintar se tiver pixels suficientes
        if pixels < len(pixels_to_paint):
            await self.send(text_data=json.dumps({"error": "Sem pixels suficientes! Aguarde recarga."}))
            return
        # Persistir no Redis e consumir saldo proporcional
        painted_cells = []
        for px in pixels_to_paint:
            try:
                # Suporte tanto para formato antigo (lat/lng) quanto novo (x/y)
                if "x" in px and "y" in px:
                    grid_x = int(px["x"])
                    grid_y = int(px["y"])
                    key = self.grid_key(grid_x, grid_y)
                    lat, lng = self.grid_to_lat_lng(grid_x, grid_y)
                elif "lat" in px and "lng" in px:
                    lat = float(px["lat"])
                    lng = float(px["lng"])
                    grid_x, grid_y = self.lat_lng_to_grid(lat, lng)
                    key = f"{lat},{lng}"
                else:
                    continue
            except (TypeError, ValueError, KeyError):
                continue
            # Cor individual por pixel, se existir, senão usa global
            px_color = px.get("color", color if color else "#ff0000")
            # print(f"[DrawConsumer] painting pixel: key={key}, color={px_color}, nickname={nickname}")
            if px_color == "transparent":
                await redis.hdel("pixel_grid", key)
                await redis.hdel("pixel_author", key)
                painted_cells.append(key)
            else:
                await redis.hset("pixel_grid", key, px_color)
                await redis.hset("pixel_author", key, nickname)
                painted_cells.append(key)
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'draw_event',
                    'x': grid_x,
                    'y': grid_y,
                    'lat': lat,
                    'lng': lng,
                    'color': px_color,
                }
            )
        # Consome saldo apenas dos pixels realmente pintados
        await redis.hincrby(user_key, "pixels", -len(painted_cells))
        
        # Envia feedback de sucesso para o usuário que pintou
        if painted_cells:
            await self.send(text_data=json.dumps({
                'success': True,
                'painted_count': len(painted_cells),
                'message': f'{len(painted_cells)} pixel(s) pintado(s) com sucesso!'
            }))

    async def draw_event(self, event):
    # print(f"[DrawConsumer] draw_event called: {event}")
        # Envia tanto coordenadas inteiras quanto lat/lng para compatibilidade
        await self.send(text_data=json.dumps({
            'x': event.get('x'),
            'y': event.get('y'),
            'lat': event.get('lat'),
            'lng': event.get('lng'),
            'color': event.get('color', '#ff0000'),
        }))
