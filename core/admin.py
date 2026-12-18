from django.contrib import admin
from .models import Farm, Membership, Asset, FinanceEntry, Task, Sensor, Reading, Subsidy


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "farm", "quantity", "unit")
    list_filter = ("category", "farm")
    search_fields = ("name", "location")


admin.site.register([Farm, Membership, FinanceEntry, Task, Sensor, Reading, Subsidy])
