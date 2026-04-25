from django.contrib import admin

from .models import ActivityLog, SystemSetting

admin.site.register(SystemSetting)
admin.site.register(ActivityLog)
