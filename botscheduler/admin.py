from django.contrib import admin
from django_celery_beat.admin import PeriodicTaskAdmin
from django_celery_beat.models import PeriodicTask

class CustomPeriodicTaskAdmin(PeriodicTaskAdmin):
    list_display = ('name', 'task', 'enabled', 'interval', 'last_run_at')
    list_filter = ('enabled', 'interval')
    search_fields = ('name', 'task', 'description')
    readonly_fields = ('last_run_at', 'total_run_count')
    list_editable = ('enabled',)

# Unregister default and register customized
admin.site.unregister(PeriodicTask)