from __future__ import annotations

from django.contrib import messages
from django.contrib.auth import get_user_model, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, UpdateView

from apps.core.mixins import AdminRequiredMixin
from apps.core.utils import log_activity
from .forms import LoginForm, ProfileUpdateForm, RegisterForm, UserAdminUpdateForm

User = get_user_model()


class CustomLoginView(LoginView):
    template_name = 'registration/login.html'
    authentication_form = LoginForm

    def form_valid(self, form):
        response = super().form_valid(form)
        if not self.request.user.is_approved:
            logout(self.request)
            messages.warning(self.request, 'Tài khoản của bạn chưa được duyệt hoặc đã bị khóa.')
            return redirect('accounts:login')
        return response


class RegisterView(CreateView):
    template_name = 'accounts/register.html'
    form_class = RegisterForm
    success_url = reverse_lazy('accounts:login')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Đăng ký thành công. Bạn có thể đăng nhập ngay.')
        log_activity(actor=self.object, action='Đăng ký tài khoản', target=self.object, description='Người dùng đăng ký mới')
        return response


class ProfileView(LoginRequiredMixin, View):
    template_name = 'accounts/profile.html'

    def get(self, request):
        form = ProfileUpdateForm(instance=request.user)
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cập nhật hồ sơ thành công.')
            log_activity(actor=request.user, action='Cập nhật hồ sơ', target=request.user, description='Người dùng cập nhật hồ sơ cá nhân')
            return redirect('accounts:profile')
        return render(request, self.template_name, {'form': form})


class UserListView(AdminRequiredMixin, View):
    template_name = 'accounts/user_list.html'

    def get(self, request):
        q = request.GET.get('q', '').strip()
        role = request.GET.get('role', '').strip()
        users = User.objects.all().order_by('-date_joined')
        if q:
            users = users.filter(Q(username__icontains=q) | Q(email__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q))
        if role:
            users = users.filter(role=role)
        paginator = Paginator(users, 12)
        page_obj = paginator.get_page(request.GET.get('page'))
        return render(request, self.template_name, {'page_obj': page_obj, 'roles': User.Roles.choices, 'q': q, 'selected_role': role})


class UserUpdateView(AdminRequiredMixin, UpdateView):
    model = User
    form_class = UserAdminUpdateForm
    template_name = 'accounts/user_form.html'
    success_url = reverse_lazy('accounts:user_list')

    def form_valid(self, form):
        messages.success(self.request, 'Đã cập nhật tài khoản.')
        response = super().form_valid(form)
        log_activity(actor=self.request.user, action='Cập nhật tài khoản', target=self.object, description='Admin cập nhật người dùng')
        return response


class ToggleApprovalView(AdminRequiredMixin, View):
    def post(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        user.is_approved = not user.is_approved
        user.save(update_fields=['is_approved'])
        log_activity(actor=request.user, action='Duyệt/khóa tài khoản', target=user, description=f'Đổi trạng thái duyệt sang {user.is_approved}')
        messages.success(request, 'Đã cập nhật trạng thái tài khoản.')
        return redirect('accounts:user_list')
