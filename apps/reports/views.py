from __future__ import annotations

from datetime import date, datetime, timedelta

from django.contrib.auth.decorators import login_required
from django.db import models
from django.http import HttpResponse
from django.shortcuts import render
from openpyxl import Workbook

from apps.catalog.models import Product
from apps.core.utils import get_setting_int
from apps.inventory.models import InventoryBalance, ProductBatch, PurchaseReceipt, SalesIssue


def _parse_date(value: str):
    if not value:
        return None
    try:
        return datetime.strptime(value, '%Y-%m-%d').date()
    except ValueError:
        return None


def _xlsx_response(workbook: Workbook, filename: str):
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename={filename}'
    workbook.save(response)
    return response


def _export_receipts_xlsx(sheet_name: str, queryset):
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    ws.append(['Mã phiếu', 'Ngày', 'Đối tác', 'Kho', 'Trạng thái', 'Tổng tiền'])
    for row in queryset:
        ws.append([row.code, str(row.receipt_date), row.supplier.name, row.warehouse.name, row.get_status_display(), float(row.total_amount)])
    return _xlsx_response(wb, f'{sheet_name}.xlsx')


def _export_issues_xlsx(sheet_name: str, queryset):
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    ws.append(['Mã phiếu', 'Ngày', 'Đối tác', 'Kho', 'Trạng thái', 'Tổng tiền'])
    for row in queryset:
        ws.append([row.code, str(row.issue_date), row.customer.name, row.warehouse.name, row.get_status_display(), float(row.total_amount)])
    return _xlsx_response(wb, f'{sheet_name}.xlsx')


@login_required
def reports_home(request):
    return render(request, 'reports/index.html')


@login_required
def inbound_report(request):
    start = _parse_date(request.GET.get('start'))
    end = _parse_date(request.GET.get('end'))
    qs = PurchaseReceipt.objects.select_related('supplier', 'warehouse').order_by('-receipt_date')
    if start:
        qs = qs.filter(receipt_date__gte=start)
    if end:
        qs = qs.filter(receipt_date__lte=end)
    if request.GET.get('export') == 'xlsx':
        return _export_receipts_xlsx('BaoCaoNhapKho', qs)
    return render(request, 'reports/report_table.html', {'title': 'Báo cáo nhập kho', 'rows': qs, 'kind': 'inbound'})


@login_required
def outbound_report(request):
    start = _parse_date(request.GET.get('start'))
    end = _parse_date(request.GET.get('end'))
    qs = SalesIssue.objects.select_related('customer', 'warehouse').order_by('-issue_date')
    if start:
        qs = qs.filter(issue_date__gte=start)
    if end:
        qs = qs.filter(issue_date__lte=end)
    if request.GET.get('export') == 'xlsx':
        return _export_issues_xlsx('BaoCaoXuatKho', qs)
    return render(request, 'reports/report_table.html', {'title': 'Báo cáo xuất kho', 'rows': qs, 'kind': 'outbound'})


@login_required
def stock_report(request):
    qs = InventoryBalance.objects.select_related('product', 'warehouse').order_by('warehouse__name', 'product__name')
    if request.GET.get('export') == 'xlsx':
        wb = Workbook()
        ws = wb.active
        ws.title = 'TonKho'
        ws.append(['Kho', 'SKU', 'Sản phẩm', 'Số lượng'])
        for row in qs:
            ws.append([row.warehouse.name, row.product.sku, row.product.name, row.quantity])
        return _xlsx_response(wb, 'bao_cao_ton_kho.xlsx')
    return render(request, 'reports/report_table.html', {'title': 'Báo cáo tồn kho', 'rows': qs, 'kind': 'stock'})


@login_required
def low_stock_report(request):
    qs = Product.objects.filter(current_stock__lte=models.F('min_stock_level')).order_by('current_stock', 'name')
    if request.GET.get('export') == 'xlsx':
        wb = Workbook()
        ws = wb.active
        ws.title = 'SapHet'
        ws.append(['SKU', 'Sản phẩm', 'Tồn hiện tại', 'Mức tối thiểu'])
        for row in qs:
            ws.append([row.sku, row.name, row.current_stock, row.min_stock_level])
        return _xlsx_response(wb, 'bao_cao_sap_het.xlsx')
    return render(request, 'reports/report_table.html', {'title': 'Báo cáo hàng sắp hết', 'rows': qs, 'kind': 'low_stock'})


@login_required
def expiry_report(request):
    today = date.today()
    warning_days = get_setting_int('expiry_warning_days', 30)
    qs = ProductBatch.objects.select_related('product', 'warehouse').filter(quantity__gt=0, expiry_date__range=(today, today + timedelta(days=warning_days))).order_by('expiry_date')
    if request.GET.get('export') == 'xlsx':
        wb = Workbook()
        ws = wb.active
        ws.title = 'SapHetHan'
        ws.append(['Kho', 'SKU', 'Sản phẩm', 'Lô', 'Hạn sử dụng', 'Số lượng'])
        for row in qs:
            ws.append([row.warehouse.name, row.product.sku, row.product.name, row.batch_number, str(row.expiry_date), row.quantity])
        return _xlsx_response(wb, 'bao_cao_sap_het_han.xlsx')
    return render(request, 'reports/report_table.html', {'title': 'Báo cáo hàng sắp hết hạn', 'rows': qs, 'kind': 'expiry'})


@login_required
def top_products_report(request):
    products = Product.objects.order_by('-current_stock', 'name')[:20]
    return render(request, 'reports/report_table.html', {'title': 'Top sản phẩm tồn nhiều', 'rows': products, 'kind': 'top_products'})
