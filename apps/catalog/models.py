from __future__ import annotations

from django.conf import settings
from django.db import models
from django.urls import reverse

from apps.core.models import SoftDeleteModel, TimeStampedModel


class NamedBase(TimeStampedModel):
    name = models.CharField(max_length=150, unique=True)
    code = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        abstract = True
        ordering = ['name']

    def __str__(self) -> str:
        return self.name


class Category(NamedBase):
    class Meta(NamedBase.Meta):
        verbose_name = 'Danh mục'
        verbose_name_plural = 'Danh mục'


class Unit(NamedBase):
    class Meta(NamedBase.Meta):
        verbose_name = 'Đơn vị tính'
        verbose_name_plural = 'Đơn vị tính'


class Brand(NamedBase):
    class Meta(NamedBase.Meta):
        verbose_name = 'Thương hiệu'
        verbose_name_plural = 'Thương hiệu'


class Warehouse(NamedBase):
    address = models.CharField(max_length=255, blank=True)

    class Meta(NamedBase.Meta):
        verbose_name = 'Kho / chi nhánh'
        verbose_name_plural = 'Kho / chi nhánh'


class StorageLocation(TimeStampedModel):
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='locations')
    code = models.CharField(max_length=50)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('warehouse', 'code')
        ordering = ['warehouse__name', 'code']
        verbose_name = 'Vị trí lưu trữ'
        verbose_name_plural = 'Vị trí lưu trữ'

    def __str__(self) -> str:
        return f'{self.warehouse.name} - {self.code}'


class Supplier(TimeStampedModel):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50, unique=True)
    contact_person = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=255, blank=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Nhà cung cấp'
        verbose_name_plural = 'Nhà cung cấp'

    def __str__(self) -> str:
        return self.name


class Customer(TimeStampedModel):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50, unique=True)
    contact_person = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=255, blank=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Khách hàng / bộ phận nhận'
        verbose_name_plural = 'Khách hàng / bộ phận nhận'

    def __str__(self) -> str:
        return self.name


class Product(TimeStampedModel, SoftDeleteModel):
    sku = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    unit = models.ForeignKey(Unit, on_delete=models.PROTECT, related_name='products')
    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name='products', null=True, blank=True)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    description = models.TextField(blank=True)
    purchase_price = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    selling_price = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    current_stock = models.PositiveIntegerField(default=0)
    min_stock_level = models.PositiveIntegerField(default=0)
    default_location = models.ForeignKey(StorageLocation, on_delete=models.SET_NULL, null=True, blank=True)
    track_batches = models.BooleanField(default=False)
    track_expiry = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Sản phẩm'
        verbose_name_plural = 'Sản phẩm'

    def __str__(self) -> str:
        return f'{self.sku} - {self.name}'

    def get_absolute_url(self):
        return reverse('catalog:product_detail', args=[self.pk])

    @property
    def is_low_stock(self) -> bool:
        return self.current_stock <= self.min_stock_level
