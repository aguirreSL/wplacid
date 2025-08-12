import os
import hashlib
import redis.asyncio as aioredis
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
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
        r = get_redis()
        user_key = f"user:{nickname}"
        exists = r.exists(user_key)
        if exists:
            context["error"] = "Apelido já existe."
            return render(request, "draw/register.html", context)
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        r.hset(user_key, mapping={"password": password_hash, "pixels": 1000, "last_recharge": 0})
        request.session["nickname"] = nickname
        return render(request, "draw/profile.html", {"nickname": nickname, "success": "Conta criada com sucesso!"})
    return render(request, "draw/register.html")
@csrf_exempt
def login(request):
    if request.method == "POST":
        nickname = request.POST.get("nickname", "").strip()
        password = request.POST.get("password", "")
        context = {"nickname": nickname, "password": password}
        r = get_redis()
        user_key = f"user:{nickname}"
        exists = r.exists(user_key)
        if not exists:
            context["error"] = "Usuário não encontrado."
            return render(request, "draw/login.html", context)
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        stored_hash = r.hget(user_key, "password")
        if password_hash != stored_hash:
            context["error"] = "Senha incorreta."
            return render(request, "draw/login.html", context)
        request.session["nickname"] = nickname
        return render(request, "draw/profile.html", {"nickname": nickname, "success": "Login realizado com sucesso!"})
    return render(request, "draw/login.html")
@csrf_exempt
def profile(request):
    nickname = request.session.get("nickname")
    if not nickname:
        return render(request, "draw/login.html", {"error": "Faça login para acessar o perfil."})
    r = get_redis()
    user_key = f"user:{nickname}"
    if request.method == "POST":
        new_nickname = request.POST.get("new_nickname", "").strip()
        new_password = request.POST.get("new_password", "")
        if new_nickname:
            r.rename(user_key, f"user:{new_nickname}")
            request.session["nickname"] = new_nickname
            nickname = new_nickname
            user_key = f"user:{nickname}"
        if new_password:
            password_hash = hashlib.sha256(new_password.encode()).hexdigest()
            r.hset(user_key, "password", password_hash)
    return render(request, "draw/profile.html", {"nickname": nickname})

from django.shortcuts import render

def index(request):
    if not request.session.get("nickname"):
        from django.shortcuts import redirect
        return redirect("/login/")
    return render(request, 'draw/index.html')

