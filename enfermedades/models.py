from django.db import models

# Tabla de Enfermedades en la base de datos
class Enfermedad(models.Model):
    nombre      = models.CharField(max_length=200)
    planta      = models.CharField(max_length=200)
    tipo        = models.CharField(max_length=100)
    severidad   = models.CharField(max_length=100)
    descripcion = models.TextField()
    causas      = models.TextField()
    soluciones  = models.TextField()
    productos   = models.TextField()
    creado      = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

# Tabla de Usuarios
class Usuario(models.Model):
    nombre   = models.CharField(max_length=200)
    correo   = models.EmailField(unique=True)
    rol      = models.CharField(max_length=50)
    activo   = models.BooleanField(default=True)
    creado   = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

# Tabla de Reportes
class Reporte(models.Model):
    titulo    = models.CharField(max_length=200)
    cultivo   = models.CharField(max_length=100)
    sintomas  = models.TextField()
    resultado = models.CharField(max_length=200)
    fecha     = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titulo