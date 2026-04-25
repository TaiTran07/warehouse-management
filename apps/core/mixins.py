from __future__ import annotations

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect

from apps.accounts.models import User


class ApprovedUserRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and not getattr(request.user, 'is_approved', True):
            messages.warning(request, 'Tài khoản của bạn chưa được duyệt hoặc đã bị khóa.')
            return redirect('accounts:profile')
        return super().dispatch(request, *args, **kwargs)


class RoleRequiredMixin(ApprovedUserRequiredMixin):
    allowed_roles: tuple[str, ...] = tuple()

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_superuser:
            return super().dispatch(request, *args, **kwargs)
        if self.allowed_roles and getattr(request.user, 'role', None) not in self.allowed_roles:
            messages.error(request, 'Bạn không có quyền truy cập chức năng này.')
            return redirect('core:dashboard')
        return super().dispatch(request, *args, **kwargs)


class AdminRequiredMixin(RoleRequiredMixin):
    allowed_roles = (User.Roles.SUPER_ADMIN, User.Roles.ADMIN)
