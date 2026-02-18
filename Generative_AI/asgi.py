"""
ASGI config for Generative_AI_for_Diagrams_as_Code_and_Code_as_Diagrams project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Generative_AI.settings')

application = get_asgi_application()
