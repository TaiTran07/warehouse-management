from __future__ import annotations

from django.db.models import Model

from apps.core.models import ActivityLog, SystemSetting

DEFAULT_SETTINGS = {
    'expiry_warning_days': ('30', 'Số ngày cảnh báo sản phẩm sắp hết hạn'),
    'default_low_stock_badge': ('1', 'Bật badge cảnh báo tồn kho thấp'),
}


def bootstrap_default_settings() -> None:
    for key, (value, description) in DEFAULT_SETTINGS.items():
        SystemSetting.objects.get_or_create(key=key, defaults={'value': value, 'description': description})


def get_setting_int(key: str, default: int = 0) -> int:
    setting = SystemSetting.objects.filter(key=key).first()
    if not setting:
        return default
    try:
        return int(setting.value)
    except (TypeError, ValueError):
        return default


def log_activity(*, actor, action: str, target: Model | None = None, description: str = '') -> None:
    ActivityLog.objects.create(
        actor=actor if getattr(actor, 'is_authenticated', False) else None,
        action=action,
        target_type=target.__class__.__name__ if target else '',
        target_id=getattr(target, 'pk', None),
        description=description,
    )
