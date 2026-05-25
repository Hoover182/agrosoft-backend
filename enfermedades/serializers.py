from rest_framework import serializers
from .models import Enfermedad, Usuario, Reporte

# Convierte los datos a JSON para la API
class EnfermedadSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Enfermedad
        fields = '__all__'

class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Usuario
        fields = '__all__'

class ReporteSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Reporte
        fields = '__all__'