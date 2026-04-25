from __future__ import annotations

from datetime import date, timedelta
import json

from django.contrib.auth.decorators import login_required
from django.db import models
from django.db.models import Sum
from django.shortcuts import render

from apps.catalog.models import Customer, Product, Supplier
from apps.core.models import ActivityLog
from apps.core.utils import get_setting_int
from apps.inventory.models import ProductBatch, PurchaseReceipt, SalesIssue


@login_required
def dashboard(request):
    today = date.today()
    warning_days = get_setting_int('expiry_warning_days', 30)
    low_stock_qs = Product.objects.filter(is_deleted=False, current_stock__lte=models.F('min_stock_level'))
    expiring_qs = ProductBatch.objects.filter(quantity__gt=0, expiry_date__range=(today, today + timedelta(days=warning_days))).select_related('product', 'warehouse')
    top_stock = Product.objects.filter(is_deleted=False).order_by('-current_stock')[:5]
    recent_activities = ActivityLog.objects.select_related('actor')[:10]

    labels = []
    inbound_series = []
    outbound_series = []
    for i in range(6, -1, -1):
        current_day = today - timedelta(days=i)
        labels.append(current_day.strftime('%d/%m'))
        inbound_total = PurchaseReceipt.objects.filter(receipt_date=current_day).aggregate(total=Sum('items__quantity'))['total'] or 0
        outbound_total = SalesIssue.objects.filter(issue_date=current_day).aggregate(total=Sum('items__quantity'))['total'] or 0
        inbound_series.append(int(inbound_total))
        outbound_series.append(int(outbound_total))

    context = {
        'stats': {
            'products': Product.objects.filter(is_deleted=False).count(),
            'stock_items': Product.objects.filter(is_deleted=False).aggregate(total=Sum('current_stock'))['total'] or 0,
            'purchase_receipts': PurchaseReceipt.objects.count(),
            'sales_issues': SalesIssue.objects.count(),
            'suppliers': Supplier.objects.count(),
            'customers': Customer.objects.count(),
            'low_stock': low_stock_qs.count(),
            'expiring': expiring_qs.count(),
        },
        'low_stock_products': low_stock_qs[:8],
        'expiring_batches': expiring_qs[:8],
        'top_stock_products': top_stock,
        'recent_activities': recent_activities,
        'chart_labels': json.dumps(labels, ensure_ascii=False),
        'inbound_series': json.dumps(inbound_series),
        'outbound_series': json.dumps(outbound_series),
    }
    return render(request, 'dashboard.html', context)
