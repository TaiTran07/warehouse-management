from django.contrib import admin

from .models import Brand, Category, Customer, Product, StorageLocation, Supplier, Unit, Warehouse

admin.site.register(Category)
admin.site.register(Unit)
admin.site.register(Brand)
admin.site.register(Warehouse)
admin.site.register(StorageLocation)
admin.site.register(Supplier)
admin.site.register(Customer)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('sku', 'name', 'category', 'current_stock', 'min_stock_level', 'is_active')
    list_filter = ('category', 'brand', 'is_active', 'track_batches', 'track_expiry')
    search_fields = ('sku', 'name')
