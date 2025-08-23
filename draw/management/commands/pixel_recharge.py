import asyncio
import os
import time
from django.core.management.base import BaseCommand
import redis.asyncio as aioredis

class Command(BaseCommand):
    help = 'Executa recarga global de pixels a cada 15 segundos para todos os usuários'

    async def pixel_recharge_loop(self):
        """
        Recarrega automaticamente 1 pixel para todos os usuários a cada 15 segundos,
        respeitando o limite máximo (max_pixels) de cada usuário.
        """
        redis_url = os.environ.get("REDIS_URL", "redis://127.0.0.1:6379")
        r = aioredis.from_url(redis_url, encoding="utf-8", decode_responses=True)

        self.stdout.write(self.style.SUCCESS("[PIXEL RECHARGE] Iniciando recarga global de pixels a cada 30 segundos..."))

        while True:
            try:
                start_time = time.time()
                keys = await r.keys("user:*")
                recharged_count = 0
                
                # Processa em lotes para melhor performance
                batch_size = 100
                for i in range(0, len(keys), batch_size):
                    batch_keys = keys[i:i + batch_size]
                    
                    for key in batch_keys:
                        nickname = key.split(":", 1)[1]
                        pixels = await r.hget(key, "pixels")
                        max_pixels = await r.hget(key, "max_pixels")
                        
                        # Define valores padrão se não existirem
                        if max_pixels is None:
                            max_pixels = 1000
                            await r.hset(key, "max_pixels", max_pixels)
                        else:
                            max_pixels = int(max_pixels)
                        
                        if pixels is None:
                            pixels = max_pixels
                            await r.hset(key, "pixels", pixels)
                        else:
                            pixels = int(pixels)
                        
                        # Adiciona 1 pixel se não exceder o limite
                        if pixels < max_pixels:
                            await r.hincrby(key, "pixels", 1)
                            await r.hset(key, "last_recharge", int(time.time()))
                            recharged_count += 1
                
                processing_time = time.time() - start_time
                # if recharged_count > 0:
                #     self.stdout.write(f"[PIXEL RECHARGE] {recharged_count} usuários receberam +1 pixel ({len(keys)} total) - Processado em {processing_time:.2f}s")
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"[PIXEL RECHARGE] Erro: {e}"))

            await asyncio.sleep(30)  # 30 segundos

    def handle(self, *args, **options):
        asyncio.run(self.pixel_recharge_loop())
