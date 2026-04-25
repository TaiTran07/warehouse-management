from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.core.urls')),
    path('tai-khoan/', include('apps.accounts.urls')),
    path('danh-muc/', include('apps.catalog.urls')),
    path('kho/', include('apps.inventory.urls')),
    path('bao-cao/', include('apps.reports.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
