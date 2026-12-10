from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve as media_serve
from rest_framework_simplejwt.views import TokenRefreshView

from config.views import health_check

apps = [
    "users",
    "products",
    "cart",
    "orders",
    "wishlist",
    "reviews",
    "notifications",
    "payments",
]

api_urlpatterns = [path("", include(f"apps.{app}.urls")) for app in apps] + [
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("health/", health_check, name="health-check"),
]

urlpatterns = [
    # Django admin lives under /django-admin/ so /admin is free for the Angular
    # admin panel. Nginx proxies this prefix to the backend in production.
    path("django-admin/", admin.site.urls),
    path("api/", include(api_urlpatterns)),
    path("api/admin/", include("apps.admin_panel.urls")),
    path("api/sellers/", include("apps.sellers.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
elif settings.SERVE_MEDIA:
    # Single-instance deployments: serve uploaded files through Django.
    urlpatterns += [
        re_path(r"^media/(?P<path>.*)$", media_serve, {"document_root": settings.MEDIA_ROOT}),
    ]
