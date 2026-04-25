from __future__ import annotations

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from apps.catalog.models import Customer, Product, Supplier, Warehouse
from apps.core.models import TimeStampedModel


class InventoryBalance(TimeStampedModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='balances')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='balances')
    quantity = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('product', 'warehouse')
        ordering = ['warehouse__name', 'product__name']
        verbose_name = 'Tồn kho theo kho'
        verbose_name_plural = 'Tồn kho theo kho'

    def __str__(self) -> str:
        return f'{self.product.name} @ {self.warehouse.name}: {self.quantity}'


class ProductBatch(TimeStampedModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='batches')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='batches')
    batch_number = models.CharField(max_length=100)
    expiry_date = models.DateField(null=True, blank=True)
    quantity = models.PositiveIntegerField(default=0)
    unit_cost = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    received_at = models.DateField(null=True, blank=True)

    class Meta:
        unique_together = ('product', 'warehouse', 'batch_number')
        ordering = ['expiry_date', 'received_at', 'batch_number']
        verbose_name = 'Lô hàng'
        verbose_name_plural = 'Lô hàng'

    def __str__(self) -> str:
        return f'{self.product.name} - {self.batch_number}'


class StockMovement(TimeStampedModel):
    class MovementTypes(models.TextChoices):
        INBOUND = 'inbound', 'Nhập kho'
        OUTBOUND = 'outbound', 'Xuất kho'
        ADJUSTMENT_IN = 'adjustment_in', 'Điều chỉnh tăng'
        ADJUSTMENT_OUT = 'adjustment_out', 'Điều chỉnh giảm'

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='movements')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='movements')
    batch = models.ForeignKey(ProductBatch, on_delete=models.SET_NULL, null=True, blank=True, related_name='movements')
    movement_type = models.CharField(max_length=20, choices=MovementTypes.choices)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    balance_after = models.PositiveIntegerField(default=0)
    note = models.CharField(max_length=255, blank=True)
    reference_type = models.CharField(max_length=50, blank=True)
    reference_id = models.PositiveIntegerField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Nhật ký kho'
        verbose_name_plural = 'Nhật ký kho'

    def __str__(self) -> str:
        return f'{self.product.name} - {self.get_movement_type_display()}'


class PurchaseReceipt(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Nháp'
        CONFIRMED = 'confirmed', 'Đã xác nhận'

    code = models.CharField(max_length=30, unique=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='purchase_receipts')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT, related_name='purchase_receipts')
    receipt_date = models.DateField()
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.DRAFT)
    attachment = models.FileField(upload_to='purchase_attachments/', blank=True, null=True)
    note = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    confirmed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='confirmed_purchase_receipts')
    confirmed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-receipt_date', '-created_at']
        verbose_name = 'Phiếu nhập kho'
        verbose_name_plural = 'Phiếu nhập kho'

    def __str__(self) -> str:
        return self.code

    @property
    def total_amount(self):
        return sum(item.line_total for item in self.items.all())


class PurchaseReceiptItem(models.Model):
    receipt = models.ForeignKey(PurchaseReceipt, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=14, decimal_places=2)
    batch_number = models.CharField(max_length=100, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    note = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = 'Dòng phiếu nhập'
        verbose_name_plural = 'Dòng phiếu nhập'

    @property
    def line_total(self):
        return self.quantity * self.unit_price


class SalesIssue(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Nháp'
        CONFIRMED = 'confirmed', 'Đã xác nhận'

    code = models.CharField(max_length=30, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='sales_issues')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT, related_name='sales_issues')
    issue_date = models.DateField()
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.DRAFT)
    attachment = models.FileField(upload_to='sales_attachments/', blank=True, null=True)
    note = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    confirmed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='confirmed_sales_issues')
    confirmed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-issue_date', '-created_at']
        verbose_name = 'Phiếu xuất kho'
        verbose_name_plural = 'Phiếu xuất kho'

    def __str__(self) -> str:
        return self.code

    @property
    def total_amount(self):
        return sum(item.line_total for item in self.items.all())


class SalesIssueItem(models.Model):
    issue = models.ForeignKey(SalesIssue, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=14, decimal_places=2)
    batch = models.ForeignKey(ProductBatch, on_delete=models.PROTECT, null=True, blank=True)
    note = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = 'Dòng phiếu xuất'
        verbose_name_plural = 'Dòng phiếu xuất'

    @property
    def line_total(self):
        return self.quantity * self.unit_price


class StockAudit(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Nháp'
        CONFIRMED = 'confirmed', 'Đã xác nhận'

    code = models.CharField(max_length=30, unique=True)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT, related_name='stock_audits')
    audit_date = models.DateField()
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.DRAFT)
    note = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    confirmed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='confirmed_stock_audits')
    confirmed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-audit_date', '-created_at']
        verbose_name = 'Phiếu kiểm kê'
        verbose_name_plural = 'Phiếu kiểm kê'

    def __str__(self) -> str:
        return self.code


class StockAuditItem(models.Model):
    audit = models.ForeignKey(StockAudit, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    system_quantity = models.PositiveIntegerField(default=0)
    actual_quantity = models.PositiveIntegerField(default=0)
    note = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = 'Dòng kiểm kê'
        verbose_name_plural = 'Dòng kiểm kê'

    @property
    def difference(self) -> int:
        return int(self.actual_quantity) - int(self.system_quantity)
