from django.contrib import admin
from .models import CartItem, Bill, BillItem


class BillItemInline(admin.TabularInline):
    model = BillItem
    extra = 0


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ["bill_number", "table", "takeaway", "grand_total", "payment_status", "created_at"]
    list_filter = ["payment_status", "takeaway", "created_at"]
    inlines = [BillItemInline]


admin.site.register(CartItem)