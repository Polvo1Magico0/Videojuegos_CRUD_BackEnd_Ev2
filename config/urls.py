from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from tienda.views import LoginJWTApiView, RefreshJWTApiView, LogoutJWTApiView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('tienda.urls')),

    # Endpoints JWT
    path('api/token/', LoginJWTApiView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', RefreshJWTApiView.as_view(), name='token_refresh'),
    path('api/token/logout/', LogoutJWTApiView.as_view(), name='token_logout'),

    # Documentacion OpenAPI / Swagger
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)