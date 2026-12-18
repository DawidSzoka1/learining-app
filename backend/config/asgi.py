import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

# WebSockety (Django Channels) dojdą w etapie 2: terminal labów, wyniki ocen na żywo.
application = get_asgi_application()
