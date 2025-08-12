
from django.shortcuts import render

def index(request):
    return render(request, 'draw/index.html')

from django.http import HttpResponse
def ok(request):
    return HttpResponse("ok")

import os
from django.http import JsonResponse
import redis.asyncio as aioredis

async def redis_test(request):
    redis_url = os.environ.get("REDIS_URL", "redis://127.0.0.1:6379")
    try:
        r = aioredis.from_url(redis_url, encoding="utf-8", decode_responses=True)
        pong = await r.ping()
        return JsonResponse({"redis_url": redis_url, "ping": pong})
    except Exception as e:
        return JsonResponse({"redis_url": redis_url, "error": str(e)})
