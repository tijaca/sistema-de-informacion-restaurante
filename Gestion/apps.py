from django.apps import AppConfig


class GestionConfig(AppConfig):
    name = "Gestion"
    verbose_name = "Gestión Restaurante"

    def ready(self):
        # Importar señales para registrar handlers
        try:
            import Gestion.signals  # noqa: F401
        except Exception:
            pass
