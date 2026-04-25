from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from apps.catalog.models import Product
from apps.core.utils import log_activity

from .models import InventoryBalance, ProductBatch, PurchaseReceipt, SalesIssue, StockAudit, StockMovement


@transaction.atomic
def confirm_purchase_receipt(receipt: PurchaseReceipt, user):
    if receipt.status == PurchaseReceipt.Status.CONFIRMED:
        return receipt
    items = list(receipt.items.select_related('product'))
    if not items:
        raise ValidationError('Phiếu nhập phải có ít nhất 1 dòng sản phẩm.')
    for item in items:
        balance, _ = InventoryBalance.objects.get_or_create(product=item.product, warehouse=receipt.warehouse, defaults={'quantity': 0})
        balance.quantity = int(balance.quantity) + int(item.quantity)
        balance.save(update_fields=['quantity', 'updated_at'])

        Product.objects.filter(pk=item.product_id).update(current_stock=F('current_stock') + item.quantity)
        if item.product.track_batches or item.product.track_expiry or item.batch_number or item.expiry_date:
            batch_number = item.batch_number or f'AUTO-{receipt.code}-{item.product.sku}'
            batch, _ = ProductBatch.objects.get_or_create(
                product=item.product,
                warehouse=receipt.warehouse,
                batch_number=batch_number,
                defaults={'expiry_date': item.expiry_date, 'quantity': 0, 'unit_cost': item.unit_price, 'received_at': receipt.receipt_date},
            )
            batch.quantity = int(batch.quantity) + int(item.quantity)
            if item.expiry_date and not batch.expiry_date:
                batch.expiry_date = item.expiry_date
            batch.unit_cost = item.unit_price
            batch.received_at = batch.received_at or receipt.receipt_date
            batch.save()
        else:
            batch = None

        product = Product.objects.get(pk=item.product_id)
        StockMovement.objects.create(
            product=item.product,
            warehouse=receipt.warehouse,
            batch=batch,
            movement_type=StockMovement.MovementTypes.INBOUND,
            quantity=item.quantity,
            balance_after=product.current_stock,
            note=f'Nhập từ phiếu {receipt.code}',
            reference_type='purchase_receipt',
            reference_id=receipt.pk,
            created_by=user,
        )

    receipt.status = PurchaseReceipt.Status.CONFIRMED
    receipt.confirmed_by = user
    receipt.confirmed_at = timezone.now()
    receipt.save(update_fields=['status', 'confirmed_by', 'confirmed_at', 'updated_at'])
    log_activity(actor=user, action='Xác nhận phiếu nhập', target=receipt, description=f'Phiếu {receipt.code}')
    return receipt


@transaction.atomic
def confirm_sales_issue(issue: SalesIssue, user):
    if issue.status == SalesIssue.Status.CONFIRMED:
        return issue
    items = list(issue.items.select_related('product', 'batch'))
    if not items:
        raise ValidationError('Phiếu xuất phải có ít nhất 1 dòng sản phẩm.')
    for item in items:
        balance, _ = InventoryBalance.objects.get_or_create(product=item.product, warehouse=issue.warehouse, defaults={'quantity': 0})
        if int(balance.quantity) < int(item.quantity):
            raise ValidationError(f'Tồn kho của {item.product.name} không đủ để xuất.')
        balance.quantity = int(balance.quantity) - int(item.quantity)
        balance.save(update_fields=['quantity', 'updated_at'])
        Product.objects.filter(pk=item.product_id).update(current_stock=F('current_stock') - item.quantity)

        if item.product.track_batches or item.product.track_expiry:
            remaining = int(item.quantity)
            if item.batch:
                if item.batch.warehouse_id != issue.warehouse_id:
                    raise ValidationError('Lô hàng không thuộc kho đang xuất.')
                if int(item.batch.quantity) < remaining:
                    raise ValidationError(f'Lô {item.batch.batch_number} không đủ số lượng.')
                item.batch.quantity = int(item.batch.quantity) - remaining
                item.batch.save(update_fields=['quantity', 'updated_at'])
                product = Product.objects.get(pk=item.product_id)
                StockMovement.objects.create(
                    product=item.product,
                    warehouse=issue.warehouse,
                    batch=item.batch,
                    movement_type=StockMovement.MovementTypes.OUTBOUND,
                    quantity=remaining,
                    balance_after=product.current_stock,
                    note=f'Xuất từ phiếu {issue.code}',
                    reference_type='sales_issue',
                    reference_id=issue.pk,
                    created_by=user,
                )
            else:
                batches = ProductBatch.objects.filter(product=item.product, warehouse=issue.warehouse, quantity__gt=0).order_by('expiry_date', 'received_at', 'id')
                if not batches.exists():
                    raise ValidationError(f'Sản phẩm {item.product.name} đang bật theo dõi lô nhưng chưa có lô khả dụng.')
                for batch in batches:
                    if remaining <= 0:
                        break
                    consume = min(remaining, int(batch.quantity))
                    batch.quantity = int(batch.quantity) - consume
                    batch.save(update_fields=['quantity', 'updated_at'])
                    remaining -= consume
                    product = Product.objects.get(pk=item.product_id)
                    StockMovement.objects.create(
                        product=item.product,
                        warehouse=issue.warehouse,
                        batch=batch,
                        movement_type=StockMovement.MovementTypes.OUTBOUND,
                        quantity=consume,
                        balance_after=product.current_stock,
                        note=f'Xuất FIFO từ phiếu {issue.code}',
                        reference_type='sales_issue',
                        reference_id=issue.pk,
                        created_by=user,
                    )
                if remaining > 0:
                    raise ValidationError(f'Không đủ lô hàng hợp lệ để xuất {item.product.name}.')
        else:
            product = Product.objects.get(pk=item.product_id)
            StockMovement.objects.create(
                product=item.product,
                warehouse=issue.warehouse,
                movement_type=StockMovement.MovementTypes.OUTBOUND,
                quantity=item.quantity,
                balance_after=product.current_stock,
                note=f'Xuất từ phiếu {issue.code}',
                reference_type='sales_issue',
                reference_id=issue.pk,
                created_by=user,
            )

    issue.status = SalesIssue.Status.CONFIRMED
    issue.confirmed_by = user
    issue.confirmed_at = timezone.now()
    issue.save(update_fields=['status', 'confirmed_by', 'confirmed_at', 'updated_at'])
    log_activity(actor=user, action='Xác nhận phiếu xuất', target=issue, description=f'Phiếu {issue.code}')
    return issue


@transaction.atomic
def confirm_stock_audit(audit: StockAudit, user):
    if audit.status == StockAudit.Status.CONFIRMED:
        return audit
    items = list(audit.items.select_related('product'))
    if not items:
        raise ValidationError('Phiếu kiểm kê phải có ít nhất 1 dòng sản phẩm.')
    for item in items:
        balance, _ = InventoryBalance.objects.get_or_create(product=item.product, warehouse=audit.warehouse, defaults={'quantity': 0})
        current = int(balance.quantity)
        diff = int(item.actual_quantity) - current
        if diff == 0:
            continue
        balance.quantity = int(item.actual_quantity)
        balance.save(update_fields=['quantity', 'updated_at'])
        Product.objects.filter(pk=item.product_id).update(current_stock=F('current_stock') + diff)
        product = Product.objects.get(pk=item.product_id)
        movement_type = StockMovement.MovementTypes.ADJUSTMENT_IN if diff > 0 else StockMovement.MovementTypes.ADJUSTMENT_OUT

        if item.product.track_batches or item.product.track_expiry:
            if diff > 0:
                batch, _ = ProductBatch.objects.get_or_create(
                    product=item.product,
                    warehouse=audit.warehouse,
                    batch_number=f'ADJ-{audit.code}-{item.product.sku}',
                    defaults={'quantity': 0, 'received_at': audit.audit_date},
                )
                batch.quantity = int(batch.quantity) + diff
                batch.save(update_fields=['quantity', 'updated_at'])
            else:
                remaining = abs(diff)
                for batch in ProductBatch.objects.filter(product=item.product, warehouse=audit.warehouse, quantity__gt=0).order_by('expiry_date', 'received_at', 'id'):
                    if remaining <= 0:
                        break
                    consume = min(remaining, int(batch.quantity))
                    batch.quantity = int(batch.quantity) - consume
                    batch.save(update_fields=['quantity', 'updated_at'])
                    remaining -= consume
        StockMovement.objects.create(
            product=item.product,
            warehouse=audit.warehouse,
            movement_type=movement_type,
            quantity=abs(diff),
            balance_after=product.current_stock,
            note=f'Điều chỉnh từ phiếu kiểm kê {audit.code}',
            reference_type='stock_audit',
            reference_id=audit.pk,
            created_by=user,
        )

    audit.status = StockAudit.Status.CONFIRMED
    audit.confirmed_by = user
    audit.confirmed_at = timezone.now()
    audit.save(update_fields=['status', 'confirmed_by', 'confirmed_at', 'updated_at'])
    log_activity(actor=user, action='Xác nhận kiểm kê', target=audit, description=f'Phiếu {audit.code}')
    return audit
