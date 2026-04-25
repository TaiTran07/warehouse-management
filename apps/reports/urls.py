from django.urls import path

from .views import expiry_report, inbound_report, low_stock_report, outbound_report, reports_home, stock_report, top_products_report

app_name = 'reports'

urlpatterns = [
    path('', reports_home, name='home'),
    path('nhap-kho/', inbound_report, name='inbound'),
    path('xuat-kho/', outbound_report, name='outbound'),
    path('ton-kho/', stock_report, name='stock'),
    path('sap-het/', low_stock_report, name='low_stock'),
    path('sap-het-han/', expiry_report, name='expiry'),
    path('top-san-pham/', top_products_report, name='top_products'),
]
