from django.apps import AppConfig


class AiWorkforceConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ai_workforce'

    def ready(self):
        import ai_workforce.signals


