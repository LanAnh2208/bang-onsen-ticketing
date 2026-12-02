from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    User, Customer, Service, ServicePrice, PriceAuditLog,
    Voucher, Order, OrderItem, PaymentTransaction, ShiftReconciliation
)

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('account_id', 'username', 'full_name', 'role', 'is_active')
    list_filter = ('role', 'is_active', 'is_staff')
    search_fields = ('account_id', 'username', 'full_name', 'email')
    readonly_fields = ('account_id',)

    fieldsets = UserAdmin.fieldsets + (
        ('Thông tin bổ sung', {'fields': ('account_id', 'full_name', 'role')}),
    )


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('is_quang_tri_local', 'subtotal')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_id', 'channel', 'visit_date', 'total_quantity', 'total_amount', 'order_status', 'ticket_status')
    list_filter = ('channel', 'order_status', 'ticket_status', 'visit_date')
    search_fields = ('order_id', 'ticket_id', 'qr_code', 'customer__phone', 'customer__customer_name')
    inlines = [OrderItemInline]


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('service_id', 'service_name', 'daily_capacity', 'service_status')
    list_filter = ('service_status',)


@admin.register(ServicePrice)
class ServicePriceAdmin(admin.ModelAdmin):
    list_display = ('service', 'ticket_type', 'day_type', 'price', 'quang_tri_price', 'updated_at')
    list_filter = ('service', 'ticket_type', 'day_type')


admin.site.register(Customer)
admin.site.register(PriceAuditLog)
admin.site.register(Voucher)
admin.site.register(PaymentTransaction)
admin.site.register(ShiftReconciliation)