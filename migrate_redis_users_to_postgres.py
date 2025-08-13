os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()
import os
import django

import os
import django
import redis
import random
import string

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()

REDIS_URL = os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379')

def random_password(length=10):
    return "senha temporaria do xet"

import os
import django
import redis
import random
import string

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()

REDIS_URL = os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379')

def random_password(length=10):
    return "senha temporaria do xet"

import os
import django
import redis
import random
import string

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()

REDIS_URL = os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379')

def random_password(length=10):
    return "senha temporaria do xet"

def migrate():
    r = redis.from_url(REDIS_URL, encoding="utf-8", decode_responses=True)
    keys = r.keys("user:*")
    migrated = 0
    for key in keys:
        nickname = key.split(":",1)[1]
        if User.objects.filter(username=nickname).exists():
            continue  # já existe no Postgres
        password = random_password()
        pixels = r.hget(key, "pixels")
        max_pixels = r.hget(key, "max_pixels")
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
    migrate()
    r = redis.from_url(REDIS_URL, encoding="utf-8", decode_responses=True)
    keys = r.keys("user:*")
    migrated = 0
    for key in keys:
        nickname = key.split(":",1)[1]
        if User.objects.filter(username=nickname).exists():
            continue  # já existe no Postgres
        password = random_password()
        pixels = r.hget(key, "pixels")
        max_pixels = r.hget(key, "max_pixels")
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
    migrate()
    r = redis.from_url(REDIS_URL, encoding="utf-8", decode_responses=True)
    keys = r.keys("user:*")
    migrated = 0
    for key in keys:
        nickname = key.split(":",1)[1]
        if User.objects.filter(username=nickname).exists():
            continue  # já existe no Postgres
        password = random_password()
        pixels = r.hget(key, "pixels")
        max_pixels = r.hget(key, "max_pixels")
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
    migrate()
    keys = r.keys("user:*")
import os
import django
import redis
import random
import string

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()

REDIS_URL = os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379')

import string
    return "senha temporaria do xet"


    r = redis.from_url(REDIS_URL, encoding="utf-8", decode_responses=True)
    keys = r.keys("user:*")
    migrated = 0
    for key in keys:
        nickname = key.split(":",1)[1]
        if User.objects.filter(username=nickname).exists():
            continue  # já existe no Postgres
        password = random_password()
        pixels = r.hget(key, "pixels")
        max_pixels = r.hget(key, "max_pixels")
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
    migrate()
REDIS_URL = os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379')


    r = redis.from_url(REDIS_URL, encoding="utf-8", decode_responses=True)
    keys = r.keys("user:*")
    migrated = 0
    for key in keys:
        nickname = key.split(":",1)[1]
        if User.objects.filter(username=nickname).exists():
            continue  # já existe no Postgres
        password = random_password()
        pixels = r.hget(key, "pixels")
        max_pixels = r.hget(key, "max_pixels")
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
    import os
    import django
    import redis
    import random
    import string

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
    django.setup()
    from django.contrib.auth import get_user_model
    User = get_user_model()

    REDIS_URL = os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379')
