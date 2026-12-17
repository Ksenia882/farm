from django.contrib import admin
from .models import Record


@admin.register(Record)
class RecordAdmin(admin.ModelAdmin):
    list_display = ("name", "section", "owner", "quantity", "unit")
    list_filter = ("section",)
    search_fields = ("name", "location", "owner__username")
