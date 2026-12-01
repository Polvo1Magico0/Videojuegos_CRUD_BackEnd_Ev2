import uuid
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Videojuego(models.Model):
    titulo = models.CharField(max_length=100)
    plataforma = models.CharField(max_length=50)
    precio = models.IntegerField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(1000000)
        ]
    )
    stock = models.IntegerField(default=0)
    portada = models.ImageField(upload_to='portadas/', null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=Q(precio__gte=0) & Q(precio__lte=1000000),
                name='precio_dentro_de_limites'
            )
        ]

    def __str__(self):
        return self.titulo

    @property
    def precio_mostrar(self):
        if self.precio == 0:
            return "Gratis"
        return self.precio

    @property
    def stock_mostrar(self):
        if self.stock > 100:
            return "+99"
        return self.stock


class SesionUsuario(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sesiones'
    )
    session_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    refresh_jti = models.CharField(max_length=100, unique=True)
    refresh_token = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_expiracion = models.DateTimeField()
    activa = models.BooleanField(default=True)
    fecha_revocacion = models.DateTimeField(null=True, blank=True)

    def esta_vigente(self):
        return self.activa and self.fecha_expiracion > timezone.now()

    def revocar(self):
        self.activa = False
        self.fecha_revocacion = timezone.now()
        self.save(update_fields=['activa', 'fecha_revocacion'])

    def __str__(self):
        estado = "Activa" if self.esta_vigente() else "Revocada/Expirada"
        return f"{self.usuario.username} - {self.session_id} ({estado})"