import os
import django
import sys
import traceback

try:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
    django.setup()
    print("[WPLACID] Django setup completed successfully")
    
    from channels.routing import ProtocolTypeRouter, URLRouter
    from channels.auth import AuthMiddlewareStack
    from django.core.asgi import get_asgi_application
    import draw.routing
    
    print("[WPLACID] All imports loaded successfully")
    
    # Get the Django ASGI application
    django_asgi_app = get_asgi_application()
    print("[WPLACID] Django ASGI application created")
    
    application = ProtocolTypeRouter({
        "http": django_asgi_app,
        "websocket": AuthMiddlewareStack(
            URLRouter(
                draw.routing.websocket_urlpatterns
            )
        ),
    })
    
    print("[WPLACID] ASGI application configured successfully")
    
except Exception as e:
    print(f"[WPLACID ERROR] Failed to setup ASGI: {e}")
    print(f"[WPLACID ERROR] Traceback: {traceback.format_exc()}")
    sys.exit(1)
