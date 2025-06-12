from django.apps import AppConfig


class BotschedulerConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'botscheduler'

    def ready(self):
        # Import signals and tasks when app is ready
        import botscheduler.signals
        import botscheduler.tasks