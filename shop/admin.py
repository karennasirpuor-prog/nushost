from django.contrib import admin
from .models import (
    Category, Product, Order, OrderLine, AdPlacement, AdRequest,
    Vendor, Coupon, Payment, CustomerAddress, StoreSetting, Wallet, WalletTransaction,
)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("title", "active")
    prepopulated_fields = {"slug": ("title",)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "vendor", "price", "stock", "active", "bestseller")
    list_filter = ("active", "bestseller", "category")
    search_fields = ("title", "description", "vendor__store_name")
    prepopulated_fields = {"slug": ("title",)}

class LineInline(admin.TabularInline):
    model = OrderLine
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "mobile", "total", "status", "payment_status", "created")
    list_filter = ("status", "payment_status")
    search_fields = ("name", "mobile", "tracking_code")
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

@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ("store_name", "user", "phone", "approved", "commission_percent", "created")
    list_filter = ("approved",)
    search_fields = ("store_name", "user__username", "phone")

@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ("code", "percent", "amount", "active", "used_count", "expires_at")
    list_filter = ("active",)
    search_fields = ("code",)

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("order", "amount_rial", "gateway", "status", "created", "verified_at")
    list_filter = ("gateway", "status")
    search_fields = ("authority", "reference_id")

@admin.register(CustomerAddress)
class CustomerAddressAdmin(admin.ModelAdmin):
    list_display = ("recipient", "user", "mobile", "city", "is_default")
    search_fields = ("recipient", "mobile", "user__username")

@admin.register(StoreSetting)
class StoreSettingAdmin(admin.ModelAdmin):
    list_display = ("key", "secret", "updated")
    search_fields = ("key",)


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ("user", "balance", "updated")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("updated",)

@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = ("wallet", "kind", "amount", "order", "created")
    list_filter = ("kind", "created")
    search_fields = ("wallet__user__username", "description", "order__id")
    readonly_fields = ("wallet", "kind", "amount", "order", "description", "created")
