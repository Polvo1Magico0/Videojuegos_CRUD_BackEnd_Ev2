from rest_framework import serializers
from .models import Videojuego


class VideojuegoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Videojuego
        fields = ['id', 'titulo', 'plataforma', 'precio', 'stock', 'portada']
        read_only_fields = ['id', 'portada']


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(
        help_text='Refresh Token que se desea revocar.'
    )