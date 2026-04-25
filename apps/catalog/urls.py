from django.urls import path

from .views import (
    BrandCreateView, BrandDeleteView, BrandListView, BrandUpdateView,
    CategoryCreateView, CategoryDeleteView, CategoryListView, CategoryUpdateView,
    CustomerCreateView, CustomerDeleteView, CustomerListView, CustomerUpdateView,
    LocationCreateView, LocationDeleteView, LocationListView, LocationUpdateView,
    ProductCreateView, ProductDeleteView, ProductDetailView, ProductListView, ProductUpdateView,
    SupplierCreateView, SupplierDeleteView, SupplierListView, SupplierUpdateView,
    UnitCreateView, UnitDeleteView, UnitListView, UnitUpdateView,
    WarehouseCreateView, WarehouseDeleteView, WarehouseListView, WarehouseUpdateView,
)

app_name = 'catalog'

urlpatterns = [
    path('san-pham/', ProductListView.as_view(), name='product_list'),
    path('san-pham/them/', ProductCreateView.as_view(), name='product_create'),
    path('san-pham/<int:pk>/', ProductDetailView.as_view(), name='product_detail'),
    path('san-pham/<int:pk>/sua/', ProductUpdateView.as_view(), name='product_update'),
    path('san-pham/<int:pk>/xoa/', ProductDeleteView.as_view(), name='product_delete'),

    path('danh-muc/', CategoryListView.as_view(), name='category_list'),
    path('danh-muc/them/', CategoryCreateView.as_view(), name='category_create'),
    path('danh-muc/<int:pk>/sua/', CategoryUpdateView.as_view(), name='category_update'),
    path('danh-muc/<int:pk>/xoa/', CategoryDeleteView.as_view(), name='category_delete'),

    path('don-vi/', UnitListView.as_view(), name='unit_list'),
    path('don-vi/them/', UnitCreateView.as_view(), name='unit_create'),
    path('don-vi/<int:pk>/sua/', UnitUpdateView.as_view(), name='unit_update'),
    path('don-vi/<int:pk>/xoa/', UnitDeleteView.as_view(), name='unit_delete'),

    path('thuong-hieu/', BrandListView.as_view(), name='brand_list'),
    path('thuong-hieu/them/', BrandCreateView.as_view(), name='brand_create'),
    path('thuong-hieu/<int:pk>/sua/', BrandUpdateView.as_view(), name='brand_update'),
    path('thuong-hieu/<int:pk>/xoa/', BrandDeleteView.as_view(), name='brand_delete'),

    path('kho/', WarehouseListView.as_view(), name='warehouse_list'),
    path('kho/them/', WarehouseCreateView.as_view(), name='warehouse_create'),
    path('kho/<int:pk>/sua/', WarehouseUpdateView.as_view(), name='warehouse_update'),
    path('kho/<int:pk>/xoa/', WarehouseDeleteView.as_view(), name='warehouse_delete'),

    path('vi-tri/', LocationListView.as_view(), name='location_list'),
    path('vi-tri/them/', LocationCreateView.as_view(), name='location_create'),
    path('vi-tri/<int:pk>/sua/', LocationUpdateView.as_view(), name='location_update'),
    path('vi-tri/<int:pk>/xoa/', LocationDeleteView.as_view(), name='location_delete'),

    path('nha-cung-cap/', SupplierListView.as_view(), name='supplier_list'),
    path('nha-cung-cap/them/', SupplierCreateView.as_view(), name='supplier_create'),
    path('nha-cung-cap/<int:pk>/sua/', SupplierUpdateView.as_view(), name='supplier_update'),
    path('nha-cung-cap/<int:pk>/xoa/', SupplierDeleteView.as_view(), name='supplier_delete'),

    path('khach-hang/', CustomerListView.as_view(), name='customer_list'),
    path('khach-hang/them/', CustomerCreateView.as_view(), name='customer_create'),
    path('khach-hang/<int:pk>/sua/', CustomerUpdateView.as_view(), name='customer_update'),
    path('khach-hang/<int:pk>/xoa/', CustomerDeleteView.as_view(), name='customer_delete'),
]
