from rest_framework import serializers
from .models import Videojuego


# Campo entero que rechaza booleanos y otros tipos de datos.
class EnteroEstrictoField(serializers.IntegerField):

    def to_internal_value(self, data):

        if isinstance(data, bool) or not isinstance(data, int):
            self.fail('invalid')

        return super().to_internal_value(data)


class VideojuegoSerializer(serializers.ModelSerializer):

    titulo = serializers.CharField(
        required=True,
        allow_blank=False,
        trim_whitespace=True,
        max_length=100,
        error_messages={
            'required': 'El título es obligatorio.',
            'blank': 'El título no puede estar vacío.',
            'max_length': 'El título no puede superar los 100 caracteres.'
        }
    )

    plataforma = serializers.CharField(
        required=True,
        allow_blank=False,
        trim_whitespace=True,
        max_length=50,
        error_messages={
            'required': 'La plataforma es obligatoria.',
            'blank': 'La plataforma no puede estar vacía.',
            'max_length': 'La plataforma no puede superar los 50 caracteres.'
        }
    )

    precio = EnteroEstrictoField(
        required=True,
        min_value=0,
        max_value=1000000,
        error_messages={
            'required': 'El precio es obligatorio.',
            'invalid': 'El precio debe ser un número entero.',
            'min_value': 'El precio no puede ser negativo.',
            'max_value': 'El precio no puede superar 1.000.000.'
        }
    )

    stock = EnteroEstrictoField(
        required=False,
        min_value=0,
        error_messages={
            'invalid': 'El stock debe ser un número entero.',
            'min_value': 'El stock no puede ser negativo.'
        }
    )

    class Meta:
        model = Videojuego

        fields = [
            'id',
            'titulo',
            'plataforma',
            'precio',
            'stock',
            'portada'
        ]

        read_only_fields = ['id', 'portada']


class LogoutSerializer(serializers.Serializer):

    refresh = serializers.CharField(
        help_text='Refresh Token que se desea revocar.'
    )