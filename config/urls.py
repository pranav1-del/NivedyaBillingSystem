from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),

    path("", include("accounts.urls")),
    path("dashboard/", include("dashboard.urls")),
    path("menu/", include("menu.urls")),
    path("tables/", include("tables.urls")),
    path("billing/", include("billing.urls")),
    path("reports/", include("reports.urls")),
    path("printer/", include("printer.urls")),
    path("settings/", include("settings_app.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)