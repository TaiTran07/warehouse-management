from django.urls import path

from .views import (
    AuditConfirmView, AuditCreateView, AuditDetailView, AuditListView,
    ExpiryAlertView, IssueConfirmView, IssueCreateView, IssueDetailView, IssueListView,
    LowStockView, MovementListView, PurchaseConfirmView, PurchaseCreateView, PurchaseDetailView, PurchaseListView,
    StockOverviewView,
)

app_name = 'inventory'

urlpatterns = [
    path('phieu-nhap/', PurchaseListView.as_view(), name='purchase_list'),
    path('phieu-nhap/them/', PurchaseCreateView.as_view(), name='purchase_create'),
    path('phieu-nhap/<int:pk>/', PurchaseDetailView.as_view(), name='purchase_detail'),
    path('phieu-nhap/<int:pk>/xac-nhan/', PurchaseConfirmView.as_view(), name='purchase_confirm'),

    path('phieu-xuat/', IssueListView.as_view(), name='issue_list'),
    path('phieu-xuat/them/', IssueCreateView.as_view(), name='issue_create'),
    path('phieu-xuat/<int:pk>/', IssueDetailView.as_view(), name='issue_detail'),
    path('phieu-xuat/<int:pk>/xac-nhan/', IssueConfirmView.as_view(), name='issue_confirm'),

    path('kiem-ke/', AuditListView.as_view(), name='audit_list'),
    path('kiem-ke/them/', AuditCreateView.as_view(), name='audit_create'),
    path('kiem-ke/<int:pk>/', AuditDetailView.as_view(), name='audit_detail'),
    path('kiem-ke/<int:pk>/xac-nhan/', AuditConfirmView.as_view(), name='audit_confirm'),

    path('ton-kho/', StockOverviewView.as_view(), name='stock_overview'),
    path('nhat-ky-kho/', MovementListView.as_view(), name='movement_list'),
    path('sap-het/', LowStockView.as_view(), name='low_stock'),
    path('sap-het-han/', ExpiryAlertView.as_view(), name='expiry_alerts'),
]
