from django.contrib import admin

from .models import Member


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ('dni', 'full_name', 'phone', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('dni', 'user__email', 'user__first_name', 'user__last_name')
