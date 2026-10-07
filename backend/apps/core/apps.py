from django.apps import AppConfig


class CoreConfig(AppConfig):
    name = "apps.core"
    verbose_name = "Core"

    def ready(self):
        from . import (
            renditions,
            schema,  # noqa: F401  (registers OpenAPI extensions)
        )
        from .caching import connect_signals

        connect_signals()
        renditions.connect_signals()
