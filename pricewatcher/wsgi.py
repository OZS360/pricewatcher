"""
WSGI config for pricewatcher project.

It exposes the WSGI callable as a module-level variable named ``application``.
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pricewatcher.settings')

application = get_wsgi_application()
