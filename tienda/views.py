from datetime import datetime, timezone as dt_timezone
import uuid

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .decorators import sesion_requerida, COOKIE_SESION
from .forms import VideojuegoForm
from .models import Videojuego, SesionUsuario
from .serializers import LogoutSerializer

User = get_user_model()


# ==========================================
# AUTENTICACION WEB (SESION EN MYSQL + JWT)
# ==========================================

def login_usuario(request):
    session_id = request.COOKIES.get(COOKIE_SESION)
    if session_id:
        try:
            uuid.UUID(str(session_id))
            if SesionUsuario.objects.filter(
                session_id=session_id,
                activa=True,
                fecha_expiracion__gt=timezone.now()
            ).exists():
                return redirect('listar_juegos')
        except ValueError:
            pass

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            usuario = form.get_user()
            refresh = RefreshToken.for_user(usuario)
            fecha_exp = datetime.fromtimestamp(refresh['exp'], tz=dt_timezone.utc)

            sesion = SesionUsuario.objects.create(
                usuario=usuario,
                refresh_jti=refresh['jti'],
                refresh_token=str(refresh),
                fecha_expiracion=fecha_exp,
            )

            response = redirect('listar_juegos')
            response.set_cookie(
                key=COOKIE_SESION,
                value=str(sesion.session_id),
                max_age=settings.SESSION_COOKIE_AGE,
                httponly=True,
                samesite='Lax',
            )
            return response
    else:
        form = AuthenticationForm()

    return render(request, 'registration/login.html', {'form': form})


def logout_usuario(request):
    if request.method == 'POST':
        session_id = request.COOKIES.get(COOKIE_SESION)
        if session_id:
            try:
                uuid.UUID(str(session_id))
                sesion = SesionUsuario.objects.filter(
                    session_id=session_id,
                    activa=True
                ).first()
                if sesion:
                    sesion.revocar()
                    try:
                        RefreshToken(sesion.refresh_token).blacklist()
                    except TokenError:
                        pass
            except ValueError:
                pass

        response = redirect('login')
        response.delete_cookie(COOKIE_SESION)
        return response

    return redirect('listar_juegos')


# ==========================================
# VISTAS HTML PROTEGIDAS CON DECORADOR PROPIO
# ==========================================

@sesion_requerida
def listar_juegos(request):
    juegos = Videojuego.objects.all()
    return render(request, 'tienda/listar.html', {'juegos': juegos})


@sesion_requerida
def crear_juego(request):
    if request.method == 'POST':
        form = VideojuegoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('listar_juegos')
    else:
        form = VideojuegoForm()
    return render(request, 'tienda/formulario.html', {'form': form})


@sesion_requerida
def editar_juego(request, id):
    juego = get_object_or_404(Videojuego, id=id)

    if request.method == 'POST':
        try:
            precio = int(request.POST.get('precio'))
            stock = int(request.POST.get('stock'))
        except (ValueError, TypeError):
            return render(request, 'tienda/editar.html', {
                'juego': juego,
                'error': 'El precio y el stock deben ser numeros enteros'
            })

        if precio < 0 or precio > 1000000:
            return render(request, 'tienda/editar.html', {
                'juego': juego,
                'error': 'El precio debe estar entre 0 y 1000000'
            })

        if stock < 0:
            return render(request, 'tienda/editar.html', {
                'juego': juego,
                'error': 'El stock no puede ser negativo'
            })

        titulo = request.POST.get('titulo', '').strip()
        plataforma = request.POST.get('plataforma', '').strip()

        if not titulo or not plataforma:
            return render(request, 'tienda/editar.html', {
                'juego': juego,
                'error': 'El titulo y la plataforma son obligatorios'
            })

        juego.titulo = titulo
        juego.plataforma = plataforma
        juego.precio = precio
        juego.stock = stock

        if request.FILES.get('portada'):
            juego.portada = request.FILES['portada']

        juego.save()
        return redirect('listar_juegos')

    return render(request, 'tienda/editar.html', {'juego': juego})


@sesion_requerida
def ver_juego(request, id):
    juego = get_object_or_404(Videojuego, id=id)
    return render(request, 'tienda/vista.html', {'juego': juego})


@sesion_requerida
def eliminar_juego(request, id):
    juego = get_object_or_404(Videojuego, id=id)

    if request.method == 'POST':
        juego.delete()
        return redirect('listar_juegos')

    return render(request, 'tienda/eliminar.html', {'juego': juego})


# ==========================================
# API REST - AUTENTICACION JWT Y SESIONES
# ==========================================

class LoginJWTApiView(TokenObtainPairView):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == status.HTTP_200_OK:
            refresh_str = response.data.get('refresh')
            token = RefreshToken(refresh_str)
            usuario = User.objects.get(id=token['user_id'])
            fecha_exp = datetime.fromtimestamp(token['exp'], tz=dt_timezone.utc)

            sesion = SesionUsuario.objects.create(
                usuario=usuario,
                refresh_jti=token['jti'],
                refresh_token=refresh_str,
                fecha_expiracion=fecha_exp,
            )
            response.data['session_id'] = str(sesion.session_id)
        return response


class RefreshJWTApiView(TokenRefreshView):
    def post(self, request, *args, **kwargs):
        old_refresh_str = request.data.get('refresh')
        old_jti = None

        if old_refresh_str:
            try:
                old_token = RefreshToken(old_refresh_str)
                old_jti = old_token['jti']
                sesion = SesionUsuario.objects.filter(refresh_jti=old_jti).first()
                if sesion and not sesion.esta_vigente():
                    return Response(
                        {'error': 'La sesion asociada a este token fue revocada o expiro'},
                        status=status.HTTP_401_UNAUTHORIZED
                    )
            except TokenError:
                pass

        response = super().post(request, *args, **kwargs)

        if response.status_code == status.HTTP_200_OK and old_jti and 'refresh' in response.data:
            new_refresh_str = response.data['refresh']
            new_token = RefreshToken(new_refresh_str)
            nueva_exp = datetime.fromtimestamp(new_token['exp'], tz=dt_timezone.utc)

            SesionUsuario.objects.filter(refresh_jti=old_jti, activa=True).update(
                refresh_jti=new_token['jti'],
                refresh_token=new_refresh_str,
                fecha_expiracion=nueva_exp,
            )

        return response


class LogoutJWTApiView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=LogoutSerializer,
        responses={
            200: OpenApiResponse(description='Sesion y Refresh Token revocados correctamente'),
            400: OpenApiResponse(description='Refresh Token ausente o invalido'),
            401: OpenApiResponse(description='Access Token ausente, invalido o vencido'),
        }
    )
    def post(self, request):
        refresh_str = request.data.get('refresh')
        if not refresh_str:
            return Response(
                {'error': 'Debes enviar el refresh token para cerrar la sesion'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            token = RefreshToken(refresh_str)
            jti = token['jti']
            token.blacklist()
        except TokenError:
            return Response(
                {'error': 'El refresh token es invalido o ya fue revocado'},
                status=status.HTTP_400_BAD_REQUEST
            )

        sesion = SesionUsuario.objects.filter(
            refresh_jti=jti,
            usuario=request.user,
            activa=True
        ).first()
        if sesion:
            sesion.revocar()

        return Response(
            {'mensaje': 'Sesion cerrada y refresh token revocado correctamente'},
            status=status.HTTP_200_OK
        )

