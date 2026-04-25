from __future__ import annotations

from django import forms

from .models import Brand, Category, Customer, Product, StorageLocation, Supplier, Unit, Warehouse


class BaseStyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'
            else:
                field.widget.attrs['class'] = f"{field.widget.attrs.get('class', '')} form-control".strip()


class CategoryForm(BaseStyledModelForm):
    class Meta:
        model = Category
        fields = ['name', 'code', 'description', 'is_active']


class UnitForm(BaseStyledModelForm):
    class Meta:
        model = Unit
        fields = ['name', 'code', 'description', 'is_active']


class BrandForm(BaseStyledModelForm):
    class Meta:
        model = Brand
        fields = ['name', 'code', 'description', 'is_active']


class WarehouseForm(BaseStyledModelForm):
    class Meta:
        model = Warehouse
        fields = ['name', 'code', 'address', 'description', 'is_active']


class StorageLocationForm(BaseStyledModelForm):
    class Meta:
        model = StorageLocation
        fields = ['warehouse', 'code', 'name', 'description', 'is_active']


class SupplierForm(BaseStyledModelForm):
    class Meta:
        model = Supplier
        fields = ['name', 'code', 'contact_person', 'phone', 'email', 'address', 'notes', 'is_active']


class CustomerForm(BaseStyledModelForm):
    class Meta:
        model = Customer
        fields = ['name', 'code', 'contact_person', 'phone', 'email', 'address', 'notes', 'is_active']


class ProductForm(BaseStyledModelForm):
    class Meta:
        model = Product
        fields = [
            'sku', 'name', 'category', 'unit', 'brand', 'image', 'description', 'purchase_price', 'selling_price',
            'min_stock_level', 'default_location', 'track_batches', 'track_expiry', 'is_active'
        ]
