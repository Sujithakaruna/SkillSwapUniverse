from django.contrib import admin
from django.urls import path, include   # include must be imported
from django.conf import settings
from django.conf.urls.static import static
from core.admin_site import admin_site  

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("console/", admin_site.urls),
    path("accounts/", include("accounts.urls")),
    path("skills/", include("skills.urls")),
    path("exchanges/", include("exchanges.urls")),
    path("payments/", include("payments.urls")),   # ← include the app urls
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
