from django.apps import AppConfig
from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver



class PatientsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "patients"

    def ready(self):
        @receiver(user_logged_in)
        def log_login(sender, request, user, **kwargs):
            AuditLog.objects.create(
                user=user,
                action="User logged in",
                ip_address=request.META.get("REMOTE_ADDR"),
            )

        @receiver(user_logged_out)
        def log_logout(sender, request, user, **kwargs):
            AuditLog.objects.create(
                user=user,
                action="User logged out",
                ip_address=request.META.get("REMOTE_ADDR"),
            )
from django.apps import AppConfig

class PatientsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'patients'

    def ready(self):
        import patients.signals
