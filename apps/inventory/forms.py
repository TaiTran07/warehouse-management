from __future__ import annotations

from django import forms
from django.forms import inlineformset_factory

from .models import (
    PurchaseReceipt,
    PurchaseReceiptItem,
    SalesIssue,
    SalesIssueItem,
    StockAudit,
    StockAuditItem,
)


class BaseStyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "form-check-input"
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            elif isinstance(field.widget, forms.ClearableFileInput):
                field.widget.attrs["class"] = "form-control"
            elif isinstance(field.widget, forms.DateInput):
                field.widget.attrs["class"] = "form-control"
            elif isinstance(field.widget, forms.Textarea):
                field.widget.attrs["class"] = "form-control"
            else:
                field.widget.attrs["class"] = "form-control"

        delete_field = self.fields.get("DELETE")
        if delete_field:
            delete_field.label = "Xóa"


class PurchaseReceiptForm(BaseStyledModelForm):
    class Meta:
        model = PurchaseReceipt
        fields = ["code", "supplier", "warehouse", "receipt_date", "status", "attachment", "note"]
        labels = {
            "code": "Mã phiếu",
            "supplier": "Nhà cung cấp",
            "warehouse": "Kho",
            "receipt_date": "Ngày nhập",
            "status": "Trạng thái",
            "attachment": "Tệp đính kèm",
            "note": "Ghi chú",
        }
        widgets = {
            "code": forms.TextInput(attrs={"placeholder": "Ví dụ: PN-20260330-001"}),
            "receipt_date": forms.DateInput(attrs={"type": "date"}),
            "note": forms.Textarea(attrs={"rows": 4, "placeholder": "Nhập ghi chú cho phiếu nhập"}),
        }


class PurchaseReceiptItemForm(BaseStyledModelForm):
    class Meta:
        model = PurchaseReceiptItem
        fields = ["product", "quantity", "unit_price", "batch_number", "expiry_date", "note"]
        labels = {
            "product": "Sản phẩm",
            "quantity": "Số lượng",
            "unit_price": "Đơn giá",
            "batch_number": "Số lô",
            "expiry_date": "Hạn sử dụng",
            "note": "Ghi chú",
        }
        widgets = {
            "quantity": forms.NumberInput(attrs={"placeholder": "Nhập số lượng"}),
            "unit_price": forms.NumberInput(attrs={"placeholder": "Nhập đơn giá"}),
            "batch_number": forms.TextInput(attrs={"placeholder": "Ví dụ: LO-202603"}),
            "expiry_date": forms.DateInput(attrs={"type": "date"}),
            "note": forms.TextInput(attrs={"placeholder": "Ghi chú dòng hàng"}),
        }


PurchaseReceiptItemFormSet = inlineformset_factory(
    PurchaseReceipt,
    PurchaseReceiptItem,
    form=PurchaseReceiptItemForm,
    extra=2,
    can_delete=True,
)


class SalesIssueForm(BaseStyledModelForm):
    class Meta:
        model = SalesIssue
        fields = ["code", "customer", "warehouse", "issue_date", "status", "attachment", "note"]
        labels = {
            "code": "Mã phiếu",
            "customer": "Khách hàng / Bộ phận nhận",
            "warehouse": "Kho",
            "issue_date": "Ngày xuất",
            "status": "Trạng thái",
            "attachment": "Tệp đính kèm",
            "note": "Ghi chú",
        }
        widgets = {
            "code": forms.TextInput(attrs={"placeholder": "Ví dụ: PX-20260330-001"}),
            "issue_date": forms.DateInput(attrs={"type": "date"}),
            "note": forms.Textarea(attrs={"rows": 4, "placeholder": "Nhập ghi chú cho phiếu xuất"}),
        }


class SalesIssueItemForm(BaseStyledModelForm):
    class Meta:
        model = SalesIssueItem
        fields = ["product", "quantity", "unit_price", "batch", "note"]
        labels = {
            "product": "Sản phẩm",
            "quantity": "Số lượng",
            "unit_price": "Đơn giá",
            "batch": "Lô hàng",
            "note": "Ghi chú",
        }
        widgets = {
            "quantity": forms.NumberInput(attrs={"placeholder": "Nhập số lượng"}),
            "unit_price": forms.NumberInput(attrs={"placeholder": "Nhập đơn giá"}),
            "note": forms.TextInput(attrs={"placeholder": "Ghi chú dòng hàng"}),
        }


SalesIssueItemFormSet = inlineformset_factory(
    SalesIssue,
    SalesIssueItem,
    form=SalesIssueItemForm,
    extra=2,
    can_delete=True,
)


class StockAuditForm(BaseStyledModelForm):
    class Meta:
        model = StockAudit
        fields = ["code", "warehouse", "audit_date", "status", "note"]
        labels = {
            "code": "Mã phiếu",
            "warehouse": "Kho",
            "audit_date": "Ngày kiểm kê",
            "status": "Trạng thái",
            "note": "Ghi chú",
        }
        widgets = {
            "code": forms.TextInput(attrs={"placeholder": "Ví dụ: KK-20260330-001"}),
            "audit_date": forms.DateInput(attrs={"type": "date"}),
            "note": forms.Textarea(attrs={"rows": 4, "placeholder": "Nhập ghi chú cho phiếu kiểm kê"}),
        }


class StockAuditItemForm(BaseStyledModelForm):
    class Meta:
        model = StockAuditItem
        fields = ["product", "system_quantity", "actual_quantity", "note"]
        labels = {
            "product": "Sản phẩm",
            "system_quantity": "Số lượng hệ thống",
            "actual_quantity": "Số lượng thực tế",
            "note": "Ghi chú",
        }
        widgets = {
            "system_quantity": forms.NumberInput(attrs={"placeholder": "Số lượng hệ thống"}),
            "actual_quantity": forms.NumberInput(attrs={"placeholder": "Số lượng thực tế"}),
            "note": forms.TextInput(attrs={"placeholder": "Ghi chú dòng kiểm kê"}),
        }


StockAuditItemFormSet = inlineformset_factory(
    StockAudit,
    StockAuditItem,
    form=StockAuditItemForm,
    extra=2,
    can_delete=True,
)