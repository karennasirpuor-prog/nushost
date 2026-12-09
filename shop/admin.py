from django.contrib import admin
from .models import Category, Product, Order, OrderLine, AdPlacement, AdRequest

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("title", "active")
    prepopulated_fields = {"slug": ("title",)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "price", "stock", "active", "bestseller")
    list_filter = ("active", "bestseller", "category")
    search_fields = ("title",)
    prepopulated_fields = {"slug": ("title",)}

class LineInline(admin.TabularInline):
    model = OrderLine
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "mobile", "total", "status", "created")
    list_filter = ("status",)
    inlines = [LineInline]

@admin.register(AdPlacement)
class PlacementAdmin(admin.ModelAdmin):
    list_display = ("name", "weekly_price", "active")

@admin.register(AdRequest)
class AdRequestAdmin(admin.ModelAdmin):
    list_display = ("advertiser", "mobile", "placement", "days", "status", "created")
    list_filter = ("status",)
    actions = ("approve", "reject")

    @admin.action(description="تأیید درخواست‌ها")
    def approve(self, request, queryset):
        queryset.filter(status="pending").update(status="approved")

    @admin.action(description="رد درخواست‌ها")
    def reject(self, request, queryset):
        queryset.filter(status="pending").update(status="rejected")
