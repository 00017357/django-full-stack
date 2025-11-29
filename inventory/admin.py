from django.contrib import admin
from .models import Product, Customer, Order, OrderItem, Sale

# Product admin
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "quantity", "created_at")
    list_filter = ("category", "created_at")
    search_fields = ("name", "category")
    ordering = ("name",)

# Customer admin
@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone")
    search_fields = ("name", "email")
    ordering = ("name",)

# Order Item Inline (to show items inside Order)
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1

# Order admin
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer", "order_date", "status")
    list_filter = ("status", "order_date")
    search_fields = ("customer__name", "customer__email")
    ordering = ("-order_date",)
    inlines = [OrderItemInline]

# Sale admin
@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ("product", "quantity", "total_price", "sale_date")
    list_filter = ("sale_date", "product")
    search_fields = ("product__name",)
    ordering = ("-sale_date",)
