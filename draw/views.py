import os
import hashlib
import redis.asyncio as aioredis
import asyncio
import threading
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

# Helper function to run async code safely
def run_async_safe(async_func):
    """Safely run async code in Django views"""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(async_func)
        loop.close()
        return result
    except Exception as e:
        print(f"[ASYNC] Error: {e}")
        return None

# Endpoint para AJAX/WebSocket: retorna pixels do usuário logado
@csrf_exempt    
def get_user_pixels(request):
    nickname = request.session.get("nickname")
    if not nickname:
        return JsonResponse({"error": "Usuário não logado."}, status=401)
    
    async def get_pixels():
        r = await get_redis()
        user_key = f"user:{nickname}"
        pixels = await r.hget(user_key, "pixels")
        return int(pixels) if pixels else 1000
    
    pixels = run_async_safe(get_pixels())
    if pixels is None:
        pixels = 1000
    return JsonResponse({"pixels": pixels})
@csrf_exempt
def admin_users(request):
    import asyncio
    if request.method == "POST":
        nickname = request.POST.get("nickname")
        pixels = request.POST.get("pixels")
        max_pixels = request.POST.get("max_pixels")
        from django.contrib.auth import get_user_model
        User = get_user_model()
        # Atualiza no banco Django se usuário existir
        try:
            user_obj = User.objects.get(username=nickname)
            if pixels is not None:
                user_obj.pixels = int(pixels)
            if max_pixels is not None:
                user_obj.max_pixels = int(max_pixels)
            user_obj.save()
            # Atualiza no Redis a partir do banco
            async def update_redis_and_ws():
                import time
                r = await get_redis()
                user_key = f"user:{nickname}"
                await r.hset(user_key, "pixels", user_obj.pixels)
                await r.hset(user_key, "max_pixels", user_obj.max_pixels)
                await r.hset(user_key, "last_recharge", int(time.time()))
                # Broadcast via Channels para atualizar saldo do usuário
                from channels.layers import get_channel_layer
                channel_layer = get_channel_layer()
                await channel_layer.group_send(
                    "draw_canvas",
                    {
                        "type": "send_pixel_update",
                        "nickname": nickname,
                        "pixels": user_obj.pixels,
                        "max_pixels": user_obj.max_pixels
                    }
                )
            run_async_safe(update_redis_and_ws())
        except User.DoesNotExist:
            # Se não existe no banco, atualiza só no Redis
            async def update():
                r = await get_redis()
                user_key = f"user:{nickname}"
                if pixels is not None:
                    await r.hset(user_key, "pixels", int(pixels))
                if max_pixels is not None:
                    await r.hset(user_key, "max_pixels", int(max_pixels))
            run_async_safe(update())
    async def get_users():
        r = await get_redis()
        keys = await r.keys("user:*")
        users = []
        for key in keys:
            nickname = key.split(":",1)[1]
            pixels = await r.hget(key, "pixels")
            max_pixels = await r.hget(key, "max_pixels")
            users.append({"nickname": nickname, "pixels": pixels, "max_pixels": max_pixels or 1000})
        return users
    users = run_async_safe(get_users())
    if users is None:
        users = []
    return render(request, "draw/admin_users.html", {"users": users})
@csrf_exempt
def delete_user(request):
    if request.method == "POST":
        nickname = request.POST.get("nickname")
        async def delete():
            r = await get_redis()
            await r.delete(f"user:{nickname}")
        run_async_safe(delete())
    from django.shortcuts import redirect
    return redirect("/admin/users/")
def get_redis():
    redis_url = os.environ.get("REDIS_URL", "redis://127.0.0.1:6379")
    return aioredis.from_url(redis_url, encoding="utf-8", decode_responses=True)
@csrf_exempt
def register(request):
    if request.method == "POST":
        nickname = request.POST.get("nickname", "").strip()
        password = request.POST.get("password", "")
        context = {"nickname": nickname, "password": password}
        if not nickname or not password:
            context["error"] = "Preencha todos os campos."
            return render(request, "draw/register.html", context)
        from django.contrib.auth import get_user_model
        User = get_user_model()
        if User.objects.filter(username=nickname).exists():
            context["error"] = "Apelido já existe."
            return render(request, "draw/register.html", context)
        # Cria usuário normal no banco PostgreSQL
        User.objects.create_user(username=nickname, password=password)
        # Opcional: salva saldo/pixels no Redis
        import hashlib
        async def save_pixels():
            r = await get_redis()
            user_key = f"user:{nickname}"
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            await r.hset(user_key, mapping={"password": password_hash, "pixels": 1000, "last_recharge": 0})
        run_async_safe(save_pixels())
        request.session["nickname"] = nickname
        from django.shortcuts import redirect
        return redirect("/")
    return render(request, "draw/register.html")
@csrf_exempt
def login(request):
    if request.method == "POST":
        nickname = request.POST.get("nickname", "").strip()
        password = request.POST.get("password", "")
        context = {"nickname": nickname, "password": password}
        
        async def check_and_login():
            r = await get_redis()
            user_key = f"user:{nickname}"
            exists = await r.exists(user_key)
            if not exists:
                return False, "Usuário não encontrado."
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            stored_hash = await r.hget(user_key, "password")
            if password_hash != stored_hash:
                return False, "Senha incorreta."
            return True, "Login successful"
        
        success, message = run_async_safe(check_and_login())
        if success:
            request.session["nickname"] = nickname
            return redirect("/")
        else:
            context["error"] = message
            return render(request, "draw/login.html", context)
    return render(request, "draw/login.html")
@csrf_exempt
def profile(request):
    nickname = request.session.get("nickname")
    if not nickname:
        return render(request, "draw/login.html", {"error": "Faça login para acessar o perfil."})
    
    async def get_profile_data():
        r = await get_redis()
        user_key = f"user:{nickname}"
        if request.method == "POST":
            new_nickname = request.POST.get("new_nickname", "").strip()
            new_password = request.POST.get("new_password", "")
            if new_nickname:
                await r.rename(user_key, f"user:{new_nickname}")
                request.session["nickname"] = new_nickname
                nickname_local = new_nickname
                user_key = f"user:{nickname_local}"
            else:
                nickname_local = nickname
            if new_password:
                password_hash = hashlib.sha256(new_password.encode()).hexdigest()
                await r.hset(user_key, "password", password_hash)
        else:
            nickname_local = nickname
        pixels = await r.hget(user_key, "pixels")
        max_pixels = await r.hget(user_key, "max_pixels")
        return {
            "nickname": nickname_local,
            "pixels": int(pixels) if pixels else 1000,
            "max_pixels": int(max_pixels) if max_pixels else 1000
        }
    
    context = run_async_safe(get_profile_data())
    if context is None:
        context = {"nickname": nickname, "pixels": 1000, "max_pixels": 1000}
    return render(request, "draw/profile.html", context)

from django.shortcuts import render

def index(request):
    nickname = request.session.get("nickname")
    if not nickname:
        from django.shortcuts import redirect
        return redirect("/login/")
    # Busca pixels do usuário
    async def get_pixels():
        r = await get_redis()
        user_key = f"user:{nickname}"
        pixels = await r.hget(user_key, "pixels")
        return int(pixels) if pixels else 1000
    
    pixels = run_async_safe(get_pixels())
    if pixels is None:
        pixels = 1000
    return render(request, 'draw/index.html', {"nickname": nickname, "pixels": pixels})
@csrf_exempt
def logout(request):
    from django.shortcuts import redirect
    request.session.flush()
    return redirect("/login/")

