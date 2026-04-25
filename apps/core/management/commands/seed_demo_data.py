from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand

from apps.accounts.models import User
from apps.catalog.models import Brand, Category, Customer, Product, StorageLocation, Supplier, Unit, Warehouse
from apps.core.utils import bootstrap_default_settings
from apps.inventory.models import PurchaseReceipt, PurchaseReceiptItem, SalesIssue, SalesIssueItem
from apps.inventory.services import confirm_purchase_receipt, confirm_sales_issue


class Command(BaseCommand):
    help = 'Tạo dữ liệu mẫu cho hệ thống quản lý kho.'

    def handle(self, *args, **options):
        bootstrap_default_settings()
        admin, _ = User.objects.get_or_create(username='admin', defaults={
            'email': 'admin@example.com',
            'role': User.Roles.SUPER_ADMIN,
            'is_staff': True,
            'is_superuser': True,
            'is_approved': True,
        })
        admin.set_password('admin123')
        admin.save()

        manager, _ = User.objects.get_or_create(username='manager', defaults={
            'email': 'manager@example.com',
            'role': User.Roles.WAREHOUSE_MANAGER,
            'is_staff': True,
            'is_approved': True,
        })
        manager.set_password('manager123')
        manager.save()

        staff, _ = User.objects.get_or_create(username='staff', defaults={
            'email': 'staff@example.com',
            'role': User.Roles.STAFF,
            'is_staff': True,
            'is_approved': True,
        })
        staff.set_password('staff123')
        staff.save()

        user, _ = User.objects.get_or_create(username='userdemo', defaults={
            'email': 'user@example.com',
            'role': User.Roles.USER,
            'is_approved': True,
        })
        user.set_password('user12345')
        user.save()

        unit_box, _ = Unit.objects.get_or_create(name='Hộp', defaults={'code': 'HOP'})
        unit_bottle, _ = Unit.objects.get_or_create(name='Chai', defaults={'code': 'CHAI'})
        unit_bag, _ = Unit.objects.get_or_create(name='Gói', defaults={'code': 'GOI'})

        cat_food, _ = Category.objects.get_or_create(name='Thực phẩm khô', defaults={'code': 'TPK'})
        cat_drink, _ = Category.objects.get_or_create(name='Đồ uống', defaults={'code': 'DOUONG'})
        cat_milk, _ = Category.objects.get_or_create(name='Sữa và dinh dưỡng', defaults={'code': 'SUA'})

        brand_a, _ = Brand.objects.get_or_create(name='An Việt', defaults={'code': 'ANVIET'})
        brand_b, _ = Brand.objects.get_or_create(name='Fresh Plus', defaults={'code': 'FPLUS'})
        brand_c, _ = Brand.objects.get_or_create(name='Green Farm', defaults={'code': 'GFARM'})

        warehouse_main, _ = Warehouse.objects.get_or_create(name='Kho trung tâm', defaults={'code': 'KTT', 'address': 'Đồng Hới, Quảng Bình'})
        warehouse_branch, _ = Warehouse.objects.get_or_create(name='Kho chi nhánh Quy Nhơn', defaults={'code': 'KQN', 'address': 'Quy Nhơn, Bình Định'})

        loc_a1, _ = StorageLocation.objects.get_or_create(warehouse=warehouse_main, code='A1', defaults={'name': 'Kệ A1'})
        loc_b2, _ = StorageLocation.objects.get_or_create(warehouse=warehouse_main, code='B2', defaults={'name': 'Kệ B2'})
        loc_c1, _ = StorageLocation.objects.get_or_create(warehouse=warehouse_branch, code='C1', defaults={'name': 'Kệ C1'})

        supplier_1, _ = Supplier.objects.get_or_create(code='NCC001', defaults={'name': 'Công ty Thực phẩm Đại Phát', 'contact_person': 'Nguyễn Hải', 'phone': '0901000001', 'email': 'daiphat@example.com', 'address': 'Huế'})
        supplier_2, _ = Supplier.objects.get_or_create(code='NCC002', defaults={'name': 'Nhà máy Nước uống Miền Trung', 'contact_person': 'Trần Nam', 'phone': '0901000002', 'email': 'nuocuong@example.com', 'address': 'Đà Nẵng'})

        customer_1, _ = Customer.objects.get_or_create(code='KH001', defaults={'name': 'Siêu thị Mini Tài Lộc', 'contact_person': 'Lê Bình', 'phone': '0912000001', 'address': 'Đồng Hới'})
        customer_2, _ = Customer.objects.get_or_create(code='KH002', defaults={'name': 'Bộ phận Bán lẻ nội bộ', 'contact_person': 'Phòng Kinh doanh', 'phone': '0912000002', 'address': 'Quy Nhơn'})

        products = [
            dict(sku='SP001', name='Mì gói cao cấp 75g', category=cat_food, unit=unit_bag, brand=brand_a, purchase_price=Decimal('6500'), selling_price=Decimal('8500'), min_stock_level=40, default_location=loc_a1, track_batches=True, track_expiry=True),
            dict(sku='SP002', name='Sữa hạt dinh dưỡng 1L', category=cat_milk, unit=unit_box, brand=brand_c, purchase_price=Decimal('28000'), selling_price=Decimal('35000'), min_stock_level=20, default_location=loc_b2, track_batches=True, track_expiry=True),
            dict(sku='SP003', name='Nước khoáng thiên nhiên 500ml', category=cat_drink, unit=unit_bottle, brand=brand_b, purchase_price=Decimal('4000'), selling_price=Decimal('6000'), min_stock_level=60, default_location=loc_c1, track_batches=True, track_expiry=True),
            dict(sku='SP004', name='Bánh quy bơ hộp thiếc', category=cat_food, unit=unit_box, brand=brand_a, purchase_price=Decimal('55000'), selling_price=Decimal('69000'), min_stock_level=15, default_location=loc_a1, track_batches=False, track_expiry=False),
            dict(sku='SP005', name='Trà trái cây đóng chai', category=cat_drink, unit=unit_bottle, brand=brand_b, purchase_price=Decimal('9000'), selling_price=Decimal('12500'), min_stock_level=25, default_location=loc_c1, track_batches=True, track_expiry=True),
        ]

        product_map = {}
        for payload in products:
            product, _ = Product.objects.get_or_create(sku=payload['sku'], defaults=payload | {'created_by': admin})
            product_map[payload['sku']] = product

        if not PurchaseReceipt.objects.exists():
            receipt_1 = PurchaseReceipt.objects.create(code='PNK-20260301-001', supplier=supplier_1, warehouse=warehouse_main, receipt_date=date.today() - timedelta(days=20), status=PurchaseReceipt.Status.DRAFT, created_by=manager, note='Nhập hàng đầu tháng')
            PurchaseReceiptItem.objects.create(receipt=receipt_1, product=product_map['SP001'], quantity=120, unit_price=Decimal('6500'), batch_number='MI-0326-A', expiry_date=date.today() + timedelta(days=120))
            PurchaseReceiptItem.objects.create(receipt=receipt_1, product=product_map['SP002'], quantity=40, unit_price=Decimal('28000'), batch_number='SUA-0326-A', expiry_date=date.today() + timedelta(days=25))
            confirm_purchase_receipt(receipt_1, manager)

            receipt_2 = PurchaseReceipt.objects.create(code='PNK-20260308-002', supplier=supplier_2, warehouse=warehouse_branch, receipt_date=date.today() - timedelta(days=12), status=PurchaseReceipt.Status.DRAFT, created_by=staff, note='Nhập cho chi nhánh')
            PurchaseReceiptItem.objects.create(receipt=receipt_2, product=product_map['SP003'], quantity=200, unit_price=Decimal('4000'), batch_number='NK-0326-B', expiry_date=date.today() + timedelta(days=90))
            PurchaseReceiptItem.objects.create(receipt=receipt_2, product=product_map['SP005'], quantity=70, unit_price=Decimal('9000'), batch_number='TRA-0326-C', expiry_date=date.today() + timedelta(days=18))
            confirm_purchase_receipt(receipt_2, staff)

            receipt_3 = PurchaseReceipt.objects.create(code='PNK-20260315-003', supplier=supplier_1, warehouse=warehouse_main, receipt_date=date.today() - timedelta(days=5), status=PurchaseReceipt.Status.DRAFT, created_by=manager, note='Bổ sung bánh quy')
            PurchaseReceiptItem.objects.create(receipt=receipt_3, product=product_map['SP004'], quantity=22, unit_price=Decimal('55000'))
            confirm_purchase_receipt(receipt_3, manager)

        if not SalesIssue.objects.exists():
            issue_1 = SalesIssue.objects.create(code='PXK-20260318-001', customer=customer_1, warehouse=warehouse_main, issue_date=date.today() - timedelta(days=4), status=SalesIssue.Status.DRAFT, created_by=staff, note='Xuất bán lẻ đại lý')
            batch_sp1 = product_map['SP001'].batches.filter(quantity__gt=0).first()
            batch_sp2 = product_map['SP002'].batches.filter(quantity__gt=0).first()
            SalesIssueItem.objects.create(issue=issue_1, product=product_map['SP001'], quantity=90, unit_price=Decimal('8500'), batch=batch_sp1)
            SalesIssueItem.objects.create(issue=issue_1, product=product_map['SP002'], quantity=24, unit_price=Decimal('35000'), batch=batch_sp2)
            confirm_sales_issue(issue_1, staff)

            issue_2 = SalesIssue.objects.create(code='PXK-20260322-002', customer=customer_2, warehouse=warehouse_branch, issue_date=date.today() - timedelta(days=1), status=SalesIssue.Status.DRAFT, created_by=manager, note='Xuất nội bộ trưng bày')
            batch_sp3 = product_map['SP003'].batches.filter(quantity__gt=0).first()
            batch_sp5 = product_map['SP005'].batches.filter(quantity__gt=0).first()
            SalesIssueItem.objects.create(issue=issue_2, product=product_map['SP003'], quantity=150, unit_price=Decimal('6000'), batch=batch_sp3)
            SalesIssueItem.objects.create(issue=issue_2, product=product_map['SP005'], quantity=50, unit_price=Decimal('12500'), batch=batch_sp5)
            confirm_sales_issue(issue_2, manager)

        self.stdout.write(self.style.SUCCESS('Đã tạo dữ liệu mẫu thành công.'))
        self.stdout.write('Tài khoản mẫu: admin/admin123 | manager/manager123 | staff/staff123 | userdemo/user12345')
