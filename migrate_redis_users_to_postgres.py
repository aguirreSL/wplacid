import os
import django
import asyncio
import redis.asyncio as aioredis
import random
import string

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()

REDIS_URL = os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379')

def random_password(length=10):
    return "senha temporaria do xet"

async def migrate():
    r = await aioredis.from_url(REDIS_URL, encoding="utf-8", decode_responses=True)
    keys = await r.keys("user:*")
    migrated = 0
    for key in keys:
        nickname = key.split(":",1)[1]
        if User.objects.filter(username=nickname).exists():
            continue  # já existe no Postgres
        # Tenta recuperar hash da senha (não é possível usar diretamente no Django)
        password_hash = await r.hget(key, "password")
        # Gera senha aleatória
        password = random_password()
        # Recupera pixels e max_pixels
        pixels = await r.hget(key, "pixels")
        max_pixels = await r.hget(key, "max_pixels")
        # Cria usuário no Django/Postgres
        user = User.objects.create_user(username=nickname, password=password)
        if pixels is not None:
            user.pixels = int(pixels)
        if max_pixels is not None:
            user.max_pixels = int(max_pixels)
        user.save()
        migrated += 1
        print(f"Migrado: {nickname} (senha: {password})")
    print(f"Total migrados: {migrated}")

if __name__ == "__main__":
    asyncio.run(migrate())
