from django.contrib import admin

from .models import GymClass, Reservation


@admin.register(GymClass)
class GymClassAdmin(admin.ModelAdmin):
    list_display = ('name', 'weekday', 'start_time', 'end_time', 'max_capacity', 'is_active')
    list_filter = ('weekday', 'is_active')
    search_fields = ('name', 'instructor')


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('gym_class', 'member', 'date', 'status')
    list_filter = ('status', 'gym_class')
