from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = (
        "timestamp",
        "user",
        "action",
        "patient",
        "ip_address",
    )
    list_filter = ("action", "timestamp")
    search_fields = ("user__username", "action", "patient__sample_id")
