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

from .marketplace_models import Wallet, WalletTransaction, ChatMessage, OrderStatusEvent, EmailOTP

@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display=("user","balance","updated")
    search_fields=("user__username","user__email")
    readonly_fields=("updated",)

@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display=("wallet","kind","direction","amount","gross_amount","commission_amount","order","created")
    list_filter=("kind","direction")
    search_fields=("wallet__user__username","description")

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display=("user","sender_is_admin","read","created")
    list_filter=("sender_is_admin","read")
    search_fields=("user__username","body")

@admin.register(OrderStatusEvent)
class OrderStatusEventAdmin(admin.ModelAdmin):
    list_display=("order","status","changed_by","created")
    list_filter=("status",)

@admin.register(EmailOTP)
class EmailOTPAdmin(admin.ModelAdmin):
    list_display=("email","created","expires_at","used","attempts")
    readonly_fields=("email","code_hash","created","expires_at","used","attempts")
