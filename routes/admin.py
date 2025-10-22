from django.contrib import admin
from .models import Airport


@admin.register(Airport)
class AirportAdmin(admin.ModelAdmin):
    """
    Simple admin interface for Airport model.
    """
    list_display = ['code', 'name', 'parent', 'position', 'duration']
    list_filter = ['position']
    search_fields = ['code', 'name']