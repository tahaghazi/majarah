"""Staging mirrors production with a short HSTS window so mistakes are recoverable."""

from .production import *  # noqa: F401,F403
from .production import env

SECURE_HSTS_SECONDS = env.int("DJANGO_SECURE_HSTS_SECONDS", default=300)
SECURE_HSTS_PRELOAD = False
