from django.contrib import admin

from .models import InventoryBalance, ProductBatch, PurchaseReceipt, PurchaseReceiptItem, SalesIssue, SalesIssueItem, StockAudit, StockAuditItem, StockMovement

admin.site.register(InventoryBalance)
admin.site.register(ProductBatch)
admin.site.register(StockMovement)


class PurchaseReceiptItemInline(admin.TabularInline):
    model = PurchaseReceiptItem
    extra = 0


@admin.register(PurchaseReceipt)
class PurchaseReceiptAdmin(admin.ModelAdmin):
    list_display = ('code', 'supplier', 'warehouse', 'receipt_date', 'status')
    inlines = [PurchaseReceiptItemInline]


class SalesIssueItemInline(admin.TabularInline):
    model = SalesIssueItem
    extra = 0


@admin.register(SalesIssue)
class SalesIssueAdmin(admin.ModelAdmin):
    list_display = ('code', 'customer', 'warehouse', 'issue_date', 'status')
    inlines = [SalesIssueItemInline]


class StockAuditItemInline(admin.TabularInline):
    model = StockAuditItem
    extra = 0


@admin.register(StockAudit)
class StockAuditAdmin(admin.ModelAdmin):
    list_display = ('code', 'warehouse', 'audit_date', 'status')
    inlines = [StockAuditItemInline]
