from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import EnfermedadViewSet, UsuarioViewSet, ReporteViewSet

router = DefaultRouter()
router.register(r'enfermedades', EnfermedadViewSet)
router.register(r'usuarios',     UsuarioViewSet)
router.register(r'reportes',     ReporteViewSet)

urlpatterns = [
    path('', include(router.urls)),
]