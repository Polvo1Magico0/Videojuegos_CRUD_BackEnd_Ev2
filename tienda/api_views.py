from django.shortcuts import get_object_or_404

from drf_spectacular.utils import extend_schema, OpenApiResponse

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import Videojuego
from .serializers import VideojuegoSerializer


# ==========================================
# API REST - VIDEOJUEGOS (PROTEGIDA CON JWT)
# ==========================================

class VideojuegoApiView(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    # GET: Obtener todos los videojuegos
    @extend_schema(
        responses={
            200: VideojuegoSerializer(many=True),
            401: OpenApiResponse(
                description='No autorizado (Access Token requerido)'
            ),
        }
    )
    def get(self, request):

        juegos = Videojuego.objects.all()

        serializer = VideojuegoSerializer(
            juegos,
            many=True,
            context={'request': request}
        )

        datos = []

        # Conservar las representaciones especiales del listado
        for juego, dato in zip(juegos, serializer.data):

            videojuego = dict(dato)

            videojuego['precio'] = juego.precio_mostrar
            videojuego['stock'] = juego.stock_mostrar

            datos.append(videojuego)

        return Response(
            datos,
            status=status.HTTP_200_OK
        )

    # POST: Crear un videojuego
    @extend_schema(
        request=VideojuegoSerializer,
        responses={
            201: VideojuegoSerializer,
            400: OpenApiResponse(description='Datos inválidos'),
            401: OpenApiResponse(
                description='No autorizado (Access Token requerido)'
            ),
        }
    )
    def post(self, request):

        serializer = VideojuegoSerializer(
            data=request.data,
            context={'request': request}
        )

        if serializer.is_valid():

            juego = serializer.save()

            return Response({
                'mensaje': 'Videojuego creado correctamente',
                'videojuego': VideojuegoSerializer(
                    juego,
                    context={'request': request}
                ).data
            }, status=status.HTTP_201_CREATED)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class VideojuegoDetalleApiView(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    # GET: Obtener un videojuego por ID
    @extend_schema(
        responses={
            200: VideojuegoSerializer,
            401: OpenApiResponse(description='No autorizado'),
            404: OpenApiResponse(description='Videojuego no encontrado'),
        }
    )
    def get(self, request, id):

        juego = get_object_or_404(Videojuego, id=id)

        serializer = VideojuegoSerializer(
            juego,
            context={'request': request}
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    # PUT: Actualizar un videojuego
    @extend_schema(
        request=VideojuegoSerializer,
        responses={
            200: VideojuegoSerializer,
            400: OpenApiResponse(description='Datos inválidos'),
            401: OpenApiResponse(description='No autorizado'),
            404: OpenApiResponse(description='Videojuego no encontrado'),
        }
    )
    def put(self, request, id):

        juego = get_object_or_404(Videojuego, id=id)

        # PUT requiere que se envíen todos los campos
        campos_obligatorios = [
            'titulo',
            'plataforma',
            'precio',
            'stock'
        ]

        if any(campo not in request.data for campo in campos_obligatorios):
            return Response({
                'error': 'Debes enviar todos los campos: titulo, plataforma, precio y stock'
                
            }, status=status.HTTP_400_BAD_REQUEST)

        serializer = VideojuegoSerializer(
            juego,
            data=request.data,
            context={'request': request}
        )

        if serializer.is_valid():

            juego = serializer.save()

            return Response({
                'mensaje': 'Videojuego actualizado correctamente',
                'id': juego.id,
                'titulo': juego.titulo,
                'plataforma': juego.plataforma,
                'precio': juego.precio,
                'stock': juego.stock
            }, status=status.HTTP_200_OK)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # DELETE: Eliminar un videojuego
    @extend_schema(
        responses={
            200: OpenApiResponse(description='Videojuego eliminado con éxito'),
            401: OpenApiResponse(description='No autorizado'),
            404: OpenApiResponse(description='Videojuego no encontrado'),
        }
    )
    def delete(self, request, id):

        juego = get_object_or_404(Videojuego, id=id)
        
        juegoEliminado = juego
        id_eliminado = juegoEliminado.id
        
        juego.delete()

        return Response({
            
            'mensaje': 'Videojuego eliminado con éxito',
            'id': id_eliminado,
            'titulo': juegoEliminado.titulo,
            'plataforma': juegoEliminado.plataforma,
            'precio': juegoEliminado.precio,
            'stock': juegoEliminado.stock
            
        }, status=status.HTTP_200_OK)