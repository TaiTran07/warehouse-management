from apps.core.utils import get_setting_int


def system_settings(_request):
    return {
        'system_expiry_warning_days': get_setting_int('expiry_warning_days', 30),
        'system_low_stock_badge': get_setting_int('default_low_stock_badge', 1),
    }
