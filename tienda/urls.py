from django.urls import path
from . import views

urlpatterns = [
    # Autenticacion web (sesiones persistentes en MySQL)
    path('login/', views.login_usuario, name='login'),
    path('logout/', views.logout_usuario, name='logout'),

    # CRUD HTML protegido con decorador propio
    path('', views.listar_juegos, name='listar_juegos'),
    path('crear/', views.crear_juego, name='crear_juego'),
    path('editar/<int:id>/', views.editar_juego, name='editar_juego'),
    path('vista/<int:id>/', views.ver_juego, name='ver_juego'),
    path('eliminar/<int:id>/', views.eliminar_juego, name='eliminar_juego'),

    # API REST - Autenticacion JWT
    path('api/token/', views.LoginJWTApiView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', views.RefreshJWTApiView.as_view(), name='token_refresh'),
    path('api/token/logout/', views.LogoutJWTApiView.as_view(), name='token_logout'),

    # API REST - Videojuegos
    path('api/videojuegos/', views.VideojuegoApiView.as_view(), name='api_videojuegos'),
    path('api/videojuegos/<int:id>/', views.VideojuegoDetalleApiView.as_view(), name='api_videojuego_detalle'),
]