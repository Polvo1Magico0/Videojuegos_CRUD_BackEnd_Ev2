import uuid
from functools import wraps
from django.shortcuts import redirect
from django.utils import timezone
from .models import SesionUsuario

COOKIE_SESION = 'balagames_session_id'


def sesion_requerida(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        session_id = request.COOKIES.get(COOKIE_SESION)

        if not session_id:
            return redirect('login')

        try:
            uuid.UUID(str(session_id))
        except ValueError:
            response = redirect('login')
            response.delete_cookie(COOKIE_SESION)
            return response

        sesion = (
            SesionUsuario.objects
            .select_related('usuario')
            .filter(
                session_id=session_id,
                activa=True,
                fecha_expiracion__gt=timezone.now()
            )
            .first()
        )

        if not sesion:
            response = redirect('login')
            response.delete_cookie(COOKIE_SESION)
            return response

        request.sesion_actual = sesion
        request.user = sesion.usuario
        return view_func(request, *args, **kwargs)

    return _wrapped_view