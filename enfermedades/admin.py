from django.contrib import admin
from .models import Enfermedad, Usuario, Reporte

admin.site.register(Enfermedad)
admin.site.register(Usuario)
admin.site.register(Reporte)