from __future__ import annotations

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Roles(models.TextChoices):
        SUPER_ADMIN = 'super_admin', 'Super Admin'
        ADMIN = 'admin', 'Admin'
        WAREHOUSE_MANAGER = 'warehouse_manager', 'Quản lý kho'
        STAFF = 'staff', 'Nhân viên'
        USER = 'user', 'Người dùng thường'

    role = models.CharField(max_length=30, choices=Roles.choices, default=Roles.USER)
    phone = models.CharField(max_length=20, blank=True)
    is_approved = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Người dùng'
        verbose_name_plural = 'Người dùng'

    def __str__(self) -> str:
        return self.get_full_name() or self.username

    @property
    def role_label(self) -> str:
        return self.get_role_display()

    @property
    def can_administer(self) -> bool:
        return self.is_superuser or self.role in {self.Roles.SUPER_ADMIN, self.Roles.ADMIN}

    @property
    def can_manage_inventory(self) -> bool:
        return self.can_administer or self.role in {self.Roles.WAREHOUSE_MANAGER, self.Roles.STAFF}
