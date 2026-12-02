from django.contrib import admin

from .models import Property


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    fields = ('title', 'description', 'property_type', 'deal_type', 'city', 'address', 'rooms', 'area', 'price', 'photo', 'owner')
    list_display = ('title', 'property_type', 'city')