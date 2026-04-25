from __future__ import annotations

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, UpdateView

from apps.accounts.models import User
from apps.core.mixins import RoleRequiredMixin
from apps.core.utils import log_activity
from .forms import BrandForm, CategoryForm, CustomerForm, ProductForm, StorageLocationForm, SupplierForm, UnitForm, WarehouseForm
from .models import Brand, Category, Customer, Product, StorageLocation, Supplier, Unit, Warehouse


class CatalogPermissionMixin(RoleRequiredMixin):
    allowed_roles = (User.Roles.SUPER_ADMIN, User.Roles.ADMIN, User.Roles.WAREHOUSE_MANAGER, User.Roles.STAFF)


class GenericMasterListView(CatalogPermissionMixin, View):
    model = None
    template_name = 'generic/list.html'
    title = ''
    columns = []
    create_url_name = ''
    update_url_name = ''
    delete_url_name = ''

    def get(self, request):
        q = request.GET.get('q', '').strip()
        queryset = self.model.objects.all().order_by('-created_at') if hasattr(self.model, 'created_at') else self.model.objects.all()
        if q:
            if hasattr(self.model, 'code'):
                queryset = queryset.filter(Q(name__icontains=q) | Q(code__icontains=q))
            else:
                queryset = queryset.filter(name__icontains=q)
        paginator = Paginator(queryset, 12)
        page_obj = paginator.get_page(request.GET.get('page'))
        context = {
            'title': self.title,
            'page_obj': page_obj,
            'columns': self.columns,
            'create_url_name': self.create_url_name,
            'update_url_name': self.update_url_name,
            'delete_url_name': self.delete_url_name,
            'q': q,
        }
        return render(request, self.template_name, context)


class GenericMasterCreateView(CatalogPermissionMixin, CreateView):
    template_name = 'generic/form.html'
    success_url = None
    title = ''

    def form_valid(self, form):
        messages.success(self.request, 'Đã lưu dữ liệu thành công.')
        response = super().form_valid(form)
        log_activity(actor=self.request.user, action='Tạo dữ liệu danh mục', target=self.object, description=self.title)
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = self.title
        return context


class GenericMasterUpdateView(CatalogPermissionMixin, UpdateView):
    template_name = 'generic/form.html'
    success_url = None
    title = ''

    def form_valid(self, form):
        messages.success(self.request, 'Đã cập nhật dữ liệu.')
        response = super().form_valid(form)
        log_activity(actor=self.request.user, action='Cập nhật dữ liệu danh mục', target=self.object, description=self.title)
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = self.title
        return context


class GenericMasterDeleteView(CatalogPermissionMixin, View):
    model = None
    success_url = None

    def post(self, request, pk):
        obj = get_object_or_404(self.model, pk=pk)
        if hasattr(obj, 'is_deleted'):
            obj.is_deleted = True
            obj.save(update_fields=['is_deleted'])
        else:
            obj.delete()
        messages.success(request, 'Đã xóa dữ liệu.')
        log_activity(actor=request.user, action='Xóa dữ liệu danh mục', target=obj, description=self.model.__name__)
        return redirect(self.success_url)


class ProductListView(CatalogPermissionMixin, View):
    template_name = 'generic/list.html'

    def get(self, request):
        q = request.GET.get('q', '').strip()
        category_id = request.GET.get('category', '').strip()
        status = request.GET.get('status', '').strip()
        products = Product.objects.filter(is_deleted=False).select_related('category', 'brand', 'unit').order_by('-created_at')
        if q:
            products = products.filter(Q(name__icontains=q) | Q(sku__icontains=q))
        if category_id:
            products = products.filter(category_id=category_id)
        if status == 'active':
            products = products.filter(is_active=True)
        elif status == 'inactive':
            products = products.filter(is_active=False)
        paginator = Paginator(products, 12)
        page_obj = paginator.get_page(request.GET.get('page'))
        context = {
            'title': 'Quản lý sản phẩm',
            'page_obj': page_obj,
            'columns': [('SKU', 'sku'), ('Tên sản phẩm', 'name'), ('Danh mục', 'category.name'), ('Tồn kho', 'current_stock'), ('Mức tối thiểu', 'min_stock_level'), ('Trạng thái', 'is_active')],
            'create_url_name': 'catalog:product_create',
            'update_url_name': 'catalog:product_update',
            'delete_url_name': 'catalog:product_delete',
            'detail_url_name': 'catalog:product_detail',
            'q': q,
            'categories': Category.objects.filter(is_active=True),
            'selected_category': category_id,
            'selected_status': status,
        }
        return render(request, self.template_name, context)


class ProductCreateView(CatalogPermissionMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'generic/form.html'
    success_url = reverse_lazy('catalog:product_list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'Tạo sản phẩm thành công.')
        response = super().form_valid(form)
        log_activity(actor=self.request.user, action='Tạo sản phẩm', target=self.object, description=self.object.name)
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Thêm sản phẩm'
        return context


class ProductUpdateView(CatalogPermissionMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'generic/form.html'
    success_url = reverse_lazy('catalog:product_list')

    def form_valid(self, form):
        messages.success(self.request, 'Cập nhật sản phẩm thành công.')
        response = super().form_valid(form)
        log_activity(actor=self.request.user, action='Sửa sản phẩm', target=self.object, description=self.object.name)
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Sửa sản phẩm'
        return context


class ProductDetailView(CatalogPermissionMixin, DetailView):
    model = Product
    template_name = 'generic/detail.html'

    def get_queryset(self):
        return Product.objects.filter(is_deleted=False).select_related('category', 'unit', 'brand', 'default_location__warehouse')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Chi tiết sản phẩm'
        context['fields'] = [
            ('SKU', self.object.sku),
            ('Tên sản phẩm', self.object.name),
            ('Danh mục', self.object.category.name),
            ('Đơn vị tính', self.object.unit.name),
            ('Thương hiệu', self.object.brand.name if self.object.brand else ''),
            ('Giá nhập', self.object.purchase_price),
            ('Giá bán', self.object.selling_price),
            ('Tồn kho', self.object.current_stock),
            ('Mức tối thiểu', self.object.min_stock_level),
            ('Vị trí mặc định', self.object.default_location),
            ('Theo dõi lô', 'Có' if self.object.track_batches else 'Không'),
            ('Theo dõi hạn', 'Có' if self.object.track_expiry else 'Không'),
            ('Mô tả', self.object.description),
        ]
        return context


class ProductDeleteView(GenericMasterDeleteView):
    model = Product
    success_url = reverse_lazy('catalog:product_list')


class CategoryListView(GenericMasterListView):
    model = Category
    title = 'Danh mục sản phẩm'
    columns = [('Tên', 'name'), ('Mã', 'code'), ('Trạng thái', 'is_active')]
    create_url_name = 'catalog:category_create'
    update_url_name = 'catalog:category_update'
    delete_url_name = 'catalog:category_delete'


class CategoryCreateView(GenericMasterCreateView):
    model = Category
    form_class = CategoryForm
    success_url = reverse_lazy('catalog:category_list')
    title = 'Thêm danh mục'


class CategoryUpdateView(GenericMasterUpdateView):
    model = Category
    form_class = CategoryForm
    success_url = reverse_lazy('catalog:category_list')
    title = 'Sửa danh mục'


class CategoryDeleteView(GenericMasterDeleteView):
    model = Category
    success_url = reverse_lazy('catalog:category_list')


class UnitListView(GenericMasterListView):
    model = Unit
    title = 'Đơn vị tính'
    columns = [('Tên', 'name'), ('Mã', 'code'), ('Trạng thái', 'is_active')]
    create_url_name = 'catalog:unit_create'
    update_url_name = 'catalog:unit_update'
    delete_url_name = 'catalog:unit_delete'


class UnitCreateView(GenericMasterCreateView):
    model = Unit
    form_class = UnitForm
    success_url = reverse_lazy('catalog:unit_list')
    title = 'Thêm đơn vị tính'


class UnitUpdateView(GenericMasterUpdateView):
    model = Unit
    form_class = UnitForm
    success_url = reverse_lazy('catalog:unit_list')
    title = 'Sửa đơn vị tính'


class UnitDeleteView(GenericMasterDeleteView):
    model = Unit
    success_url = reverse_lazy('catalog:unit_list')


class BrandListView(GenericMasterListView):
    model = Brand
    title = 'Thương hiệu'
    columns = [('Tên', 'name'), ('Mã', 'code'), ('Trạng thái', 'is_active')]
    create_url_name = 'catalog:brand_create'
    update_url_name = 'catalog:brand_update'
    delete_url_name = 'catalog:brand_delete'


class BrandCreateView(GenericMasterCreateView):
    model = Brand
    form_class = BrandForm
    success_url = reverse_lazy('catalog:brand_list')
    title = 'Thêm thương hiệu'


class BrandUpdateView(GenericMasterUpdateView):
    model = Brand
    form_class = BrandForm
    success_url = reverse_lazy('catalog:brand_list')
    title = 'Sửa thương hiệu'


class BrandDeleteView(GenericMasterDeleteView):
    model = Brand
    success_url = reverse_lazy('catalog:brand_list')


class WarehouseListView(GenericMasterListView):
    model = Warehouse
    title = 'Kho / chi nhánh'
    columns = [('Tên', 'name'), ('Mã', 'code'), ('Địa chỉ', 'address'), ('Trạng thái', 'is_active')]
    create_url_name = 'catalog:warehouse_create'
    update_url_name = 'catalog:warehouse_update'
    delete_url_name = 'catalog:warehouse_delete'


class WarehouseCreateView(GenericMasterCreateView):
    model = Warehouse
    form_class = WarehouseForm
    success_url = reverse_lazy('catalog:warehouse_list')
    title = 'Thêm kho'


class WarehouseUpdateView(GenericMasterUpdateView):
    model = Warehouse
    form_class = WarehouseForm
    success_url = reverse_lazy('catalog:warehouse_list')
    title = 'Sửa kho'


class WarehouseDeleteView(GenericMasterDeleteView):
    model = Warehouse
    success_url = reverse_lazy('catalog:warehouse_list')


class LocationListView(GenericMasterListView):
    model = StorageLocation
    title = 'Vị trí lưu trữ'
    columns = [('Kho', 'warehouse.name'), ('Mã', 'code'), ('Tên', 'name'), ('Trạng thái', 'is_active')]
    create_url_name = 'catalog:location_create'
    update_url_name = 'catalog:location_update'
    delete_url_name = 'catalog:location_delete'


class LocationCreateView(GenericMasterCreateView):
    model = StorageLocation
    form_class = StorageLocationForm
    success_url = reverse_lazy('catalog:location_list')
    title = 'Thêm vị trí lưu trữ'


class LocationUpdateView(GenericMasterUpdateView):
    model = StorageLocation
    form_class = StorageLocationForm
    success_url = reverse_lazy('catalog:location_list')
    title = 'Sửa vị trí lưu trữ'


class LocationDeleteView(GenericMasterDeleteView):
    model = StorageLocation
    success_url = reverse_lazy('catalog:location_list')


class SupplierListView(GenericMasterListView):
    model = Supplier
    title = 'Nhà cung cấp'
    columns = [('Mã', 'code'), ('Tên', 'name'), ('Liên hệ', 'contact_person'), ('SĐT', 'phone')]
    create_url_name = 'catalog:supplier_create'
    update_url_name = 'catalog:supplier_update'
    delete_url_name = 'catalog:supplier_delete'


class SupplierCreateView(GenericMasterCreateView):
    model = Supplier
    form_class = SupplierForm
    success_url = reverse_lazy('catalog:supplier_list')
    title = 'Thêm nhà cung cấp'


class SupplierUpdateView(GenericMasterUpdateView):
    model = Supplier
    form_class = SupplierForm
    success_url = reverse_lazy('catalog:supplier_list')
    title = 'Sửa nhà cung cấp'


class SupplierDeleteView(GenericMasterDeleteView):
    model = Supplier
    success_url = reverse_lazy('catalog:supplier_list')


class CustomerListView(GenericMasterListView):
    model = Customer
    title = 'Khách hàng / bộ phận nhận'
    columns = [('Mã', 'code'), ('Tên', 'name'), ('Liên hệ', 'contact_person'), ('SĐT', 'phone')]
    create_url_name = 'catalog:customer_create'
    update_url_name = 'catalog:customer_update'
    delete_url_name = 'catalog:customer_delete'


class CustomerCreateView(GenericMasterCreateView):
    model = Customer
    form_class = CustomerForm
    success_url = reverse_lazy('catalog:customer_list')
    title = 'Thêm khách hàng'


class CustomerUpdateView(GenericMasterUpdateView):
    model = Customer
    form_class = CustomerForm
    success_url = reverse_lazy('catalog:customer_list')
    title = 'Sửa khách hàng'


class CustomerDeleteView(GenericMasterDeleteView):
    model = Customer
    success_url = reverse_lazy('catalog:customer_list')
