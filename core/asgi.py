import os
import django
import sys
import traceback

try:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
    django.setup()
    print("[WPLACID] Django setup completed successfully")
    
    from django.core.asgi import get_asgi_application
    
    # Test with simple HTTP first to isolate the problem
    application = get_asgi_application()
    print("[WPLACID] Simple HTTP ASGI application created (WebSocket disabled for debugging)")
    
except Exception as e:
    print(f"[WPLACID ERROR] Failed to setup ASGI: {e}")
    print(f"[WPLACID ERROR] Traceback: {traceback.format_exc()}")
    sys.exit(1)
