"""
URL Configuration for sweet_medjool project.
"""
from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from apps.api import ProductViewSet, OrderViewSet, UserViewSet
import os

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'users', UserViewSet, basename='user')

# Root of the frontend (one directory above backend/)
FRONTEND_DIR = settings.BASE_DIR.parent


def serve_frontend(request):
    """Serve the frontend index.html from the project root."""
    from django.http import FileResponse, Http404
    index_path = FRONTEND_DIR / 'index.html'
    if not index_path.exists():
        raise Http404('Frontend index.html not found')
    return FileResponse(open(index_path, 'rb'), content_type='text/html')


def serve_frontend_asset(request, path):
    """Serve static assets (CSS, JS, images) from the project root."""
    return serve(request, path, document_root=FRONTEND_DIR)


urlpatterns = [
    # ── Frontend ──────────────────────────────────────
    path('', serve_frontend, name='frontend'),
    re_path(r'^(?!api/|admin/|media/)(?P<path>.+)$', serve_frontend_asset),
    # ── API ───────────────────────────────────────────
    path('admin/', admin.site.urls),
    path('api/v1/', include(router.urls)),
    path('api/v1/auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/v1/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

