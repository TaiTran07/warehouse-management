from __future__ import annotations

from datetime import date, timedelta

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from apps.accounts.models import User
from apps.catalog.models import Product, Warehouse
from apps.core.mixins import RoleRequiredMixin
from apps.core.utils import get_setting_int, log_activity

from .forms import PurchaseReceiptForm, PurchaseReceiptItemFormSet, SalesIssueForm, SalesIssueItemFormSet, StockAuditForm, StockAuditItemFormSet
from .models import InventoryBalance, ProductBatch, PurchaseReceipt, SalesIssue, StockAudit, StockMovement
from .services import confirm_purchase_receipt, confirm_sales_issue, confirm_stock_audit


class InventoryPermissionMixin(RoleRequiredMixin):
    allowed_roles = (User.Roles.SUPER_ADMIN, User.Roles.ADMIN, User.Roles.WAREHOUSE_MANAGER, User.Roles.STAFF)


class PurchaseListView(InventoryPermissionMixin, View):
    template_name = 'inventory/purchase_list.html'

    def get(self, request):
        q = request.GET.get('q', '').strip()
        status = request.GET.get('status', '').strip()
        receipts = PurchaseReceipt.objects.select_related('supplier', 'warehouse', 'created_by').order_by('-receipt_date', '-created_at')
        if q:
            receipts = receipts.filter(Q(code__icontains=q) | Q(supplier__name__icontains=q))
        if status:
            receipts = receipts.filter(status=status)
        page_obj = Paginator(receipts, 12).get_page(request.GET.get('page'))
        return render(request, self.template_name, {'page_obj': page_obj, 'q': q, 'selected_status': status, 'statuses': PurchaseReceipt.Status.choices})


class PurchaseCreateView(InventoryPermissionMixin, View):
    template_name = 'inventory/purchase_form.html'

    def get(self, request):
        form = PurchaseReceiptForm(initial={'receipt_date': date.today(), 'status': PurchaseReceipt.Status.CONFIRMED})
        formset = PurchaseReceiptItemFormSet(prefix='items')
        return render(request, self.template_name, {'form': form, 'formset': formset, 'title': 'Tạo phiếu nhập kho'})

    def post(self, request):
        form = PurchaseReceiptForm(request.POST, request.FILES)
        formset = PurchaseReceiptItemFormSet(request.POST, prefix='items')
        if form.is_valid() and formset.is_valid():
            receipt = form.save(commit=False)
            receipt.created_by = request.user
            receipt.save()
            formset.instance = receipt
            formset.save()
            try:
                if receipt.status == PurchaseReceipt.Status.CONFIRMED:
                    confirm_purchase_receipt(receipt, request.user)
                log_activity(actor=request.user, action='Tạo phiếu nhập', target=receipt, description=receipt.code)
                messages.success(request, 'Đã lưu phiếu nhập kho thành công.')
                return redirect('inventory:purchase_detail', pk=receipt.pk)
            except ValidationError as exc:
                receipt.delete()
                messages.error(request, exc.message)
        return render(request, self.template_name, {'form': form, 'formset': formset, 'title': 'Tạo phiếu nhập kho'})


class PurchaseDetailView(InventoryPermissionMixin, View):
    template_name = 'inventory/purchase_detail.html'

    def get(self, request, pk):
        receipt = get_object_or_404(PurchaseReceipt.objects.select_related('supplier', 'warehouse', 'created_by', 'confirmed_by'), pk=pk)
        return render(request, self.template_name, {'receipt': receipt})


class PurchaseConfirmView(InventoryPermissionMixin, View):
    def post(self, request, pk):
        receipt = get_object_or_404(PurchaseReceipt, pk=pk)
        try:
            confirm_purchase_receipt(receipt, request.user)
            messages.success(request, 'Đã xác nhận phiếu nhập kho.')
        except ValidationError as exc:
            messages.error(request, exc.message)
        return redirect('inventory:purchase_detail', pk=pk)


class IssueListView(InventoryPermissionMixin, View):
    template_name = 'inventory/issue_list.html'

    def get(self, request):
        q = request.GET.get('q', '').strip()
        status = request.GET.get('status', '').strip()
        issues = SalesIssue.objects.select_related('customer', 'warehouse', 'created_by').order_by('-issue_date', '-created_at')
        if q:
            issues = issues.filter(Q(code__icontains=q) | Q(customer__name__icontains=q))
        if status:
            issues = issues.filter(status=status)
        page_obj = Paginator(issues, 12).get_page(request.GET.get('page'))
        return render(request, self.template_name, {'page_obj': page_obj, 'q': q, 'selected_status': status, 'statuses': SalesIssue.Status.choices})


class IssueCreateView(InventoryPermissionMixin, View):
    template_name = 'inventory/issue_form.html'

    def get(self, request):
        form = SalesIssueForm(initial={'issue_date': date.today(), 'status': SalesIssue.Status.CONFIRMED})
        formset = SalesIssueItemFormSet(prefix='items')
        return render(request, self.template_name, {'form': form, 'formset': formset, 'title': 'Tạo phiếu xuất kho'})

    def post(self, request):
        form = SalesIssueForm(request.POST, request.FILES)
        formset = SalesIssueItemFormSet(request.POST, prefix='items')
        if form.is_valid() and formset.is_valid():
            issue = form.save(commit=False)
            issue.created_by = request.user
            issue.save()
            formset.instance = issue
            formset.save()
            try:
                if issue.status == SalesIssue.Status.CONFIRMED:
                    confirm_sales_issue(issue, request.user)
                log_activity(actor=request.user, action='Tạo phiếu xuất', target=issue, description=issue.code)
                messages.success(request, 'Đã lưu phiếu xuất kho thành công.')
                return redirect('inventory:issue_detail', pk=issue.pk)
            except ValidationError as exc:
                issue.delete()
                messages.error(request, exc.message)
        return render(request, self.template_name, {'form': form, 'formset': formset, 'title': 'Tạo phiếu xuất kho'})


class IssueDetailView(InventoryPermissionMixin, View):
    template_name = 'inventory/issue_detail.html'

    def get(self, request, pk):
        issue = get_object_or_404(SalesIssue.objects.select_related('customer', 'warehouse', 'created_by', 'confirmed_by'), pk=pk)
        return render(request, self.template_name, {'issue': issue})


class IssueConfirmView(InventoryPermissionMixin, View):
    def post(self, request, pk):
        issue = get_object_or_404(SalesIssue, pk=pk)
        try:
            confirm_sales_issue(issue, request.user)
            messages.success(request, 'Đã xác nhận phiếu xuất kho.')
        except ValidationError as exc:
            messages.error(request, exc.message)
        return redirect('inventory:issue_detail', pk=pk)


class AuditListView(InventoryPermissionMixin, View):
    template_name = 'inventory/audit_list.html'

    def get(self, request):
        q = request.GET.get('q', '').strip()
        audits = StockAudit.objects.select_related('warehouse').order_by('-audit_date', '-created_at')
        if q:
            audits = audits.filter(Q(code__icontains=q) | Q(warehouse__name__icontains=q))
        page_obj = Paginator(audits, 12).get_page(request.GET.get('page'))
        return render(request, self.template_name, {'page_obj': page_obj, 'q': q})


class AuditCreateView(InventoryPermissionMixin, View):
    template_name = 'inventory/audit_form.html'

    def get(self, request):
        form = StockAuditForm(initial={'audit_date': date.today(), 'status': StockAudit.Status.DRAFT})
        formset = StockAuditItemFormSet(prefix='items')
        return render(request, self.template_name, {'form': form, 'formset': formset, 'title': 'Tạo phiếu kiểm kê'})

    def post(self, request):
        form = StockAuditForm(request.POST)
        formset = StockAuditItemFormSet(request.POST, prefix='items')
        if form.is_valid() and formset.is_valid():
            audit = form.save(commit=False)
            audit.created_by = request.user
            audit.save()
            formset.instance = audit
            items = formset.save(commit=False)
            for item in items:
                if not item.system_quantity:
                    balance = InventoryBalance.objects.filter(product=item.product, warehouse=audit.warehouse).first()
                    item.system_quantity = balance.quantity if balance else 0
                item.audit = audit
                item.save()
            for deleted in formset.deleted_objects:
                deleted.delete()
            try:
                if audit.status == StockAudit.Status.CONFIRMED:
                    confirm_stock_audit(audit, request.user)
                log_activity(actor=request.user, action='Tạo phiếu kiểm kê', target=audit, description=audit.code)
                messages.success(request, 'Đã lưu phiếu kiểm kê.')
                return redirect('inventory:audit_detail', pk=audit.pk)
            except ValidationError as exc:
                audit.delete()
                messages.error(request, exc.message)
        return render(request, self.template_name, {'form': form, 'formset': formset, 'title': 'Tạo phiếu kiểm kê'})


class AuditDetailView(InventoryPermissionMixin, View):
    template_name = 'inventory/audit_detail.html'

    def get(self, request, pk):
        audit = get_object_or_404(StockAudit.objects.select_related('warehouse', 'created_by', 'confirmed_by'), pk=pk)
        return render(request, self.template_name, {'audit': audit})


class AuditConfirmView(InventoryPermissionMixin, View):
    def post(self, request, pk):
        audit = get_object_or_404(StockAudit, pk=pk)
        try:
            confirm_stock_audit(audit, request.user)
            messages.success(request, 'Đã xác nhận kiểm kê và điều chỉnh tồn kho.')
        except ValidationError as exc:
            messages.error(request, exc.message)
        return redirect('inventory:audit_detail', pk=pk)


class StockOverviewView(InventoryPermissionMixin, View):
    template_name = 'inventory/stock_overview.html'

    def get(self, request):
        q = request.GET.get('q', '').strip()
        warehouse_id = request.GET.get('warehouse', '').strip()
        balances = InventoryBalance.objects.select_related('product', 'warehouse', 'product__category').order_by('product__name')
        if q:
            balances = balances.filter(Q(product__name__icontains=q) | Q(product__sku__icontains=q))
        if warehouse_id:
            balances = balances.filter(warehouse_id=warehouse_id)
        page_obj = Paginator(balances, 20).get_page(request.GET.get('page'))
        return render(request, self.template_name, {'page_obj': page_obj, 'q': q, 'warehouses': Warehouse.objects.filter(is_active=True), 'selected_warehouse': warehouse_id})


class MovementListView(InventoryPermissionMixin, View):
    template_name = 'inventory/movement_list.html'

    def get(self, request):
        q = request.GET.get('q', '').strip()
        movement_type = request.GET.get('type', '').strip()
        movements = StockMovement.objects.select_related('product', 'warehouse', 'created_by', 'batch').order_by('-created_at')
        if q:
            movements = movements.filter(Q(product__name__icontains=q) | Q(reference_type__icontains=q) | Q(note__icontains=q))
        if movement_type:
            movements = movements.filter(movement_type=movement_type)
        page_obj = Paginator(movements, 20).get_page(request.GET.get('page'))
        return render(request, self.template_name, {'page_obj': page_obj, 'q': q, 'selected_type': movement_type, 'types': StockMovement.MovementTypes.choices})


class LowStockView(InventoryPermissionMixin, View):
    template_name = 'inventory/low_stock.html'

    def get(self, request):
        products = Product.objects.filter(is_deleted=False, current_stock__lte=F('min_stock_level')).order_by('current_stock', 'name')
        page_obj = Paginator(products, 20).get_page(request.GET.get('page'))
        return render(request, self.template_name, {'page_obj': page_obj})


class ExpiryAlertView(InventoryPermissionMixin, View):
    template_name = 'inventory/expiry_alerts.html'

    def get(self, request):
        days = get_setting_int('expiry_warning_days', 30)
        today = date.today()
        warning_date = today + timedelta(days=days)
        state = request.GET.get('state', 'warning')
        batches = ProductBatch.objects.select_related('product', 'warehouse').filter(quantity__gt=0)
        if state == 'expired':
            batches = batches.filter(expiry_date__lt=today)
        else:
            batches = batches.filter(expiry_date__range=(today, warning_date))
        page_obj = Paginator(batches.order_by('expiry_date'), 20).get_page(request.GET.get('page'))
        return render(request, self.template_name, {'page_obj': page_obj, 'state': state, 'warning_days': days})
