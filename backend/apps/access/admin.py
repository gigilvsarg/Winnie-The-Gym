from django.contrib import admin

from .models import AccessLog


@admin.register(AccessLog)
class AccessLogAdmin(admin.ModelAdmin):
    list_display = ('member', 'timestamp', 'result', 'reason')
    list_filter = ('result',)
    date_hierarchy = 'timestamp'
