from django.contrib import admin
from django.urls import path, include
from enfermedades import views

urlpatterns = [
    path('admin/',                 admin.site.urls),
    path('api/',                   include('enfermedades.urls')),
    path('',                       views.login_view,          name='login'),
    path('logout/',                views.logout_view,         name='logout'),
    path('inicio/',                views.index,               name='index'),
    path('enfermedades/',          views.lista_enfermedades,  name='enfermedades'),
    path('enfermedades/<int:pk>/', views.detalle_enfermedad,  name='detalle'),
    path('analisis/',              views.analisis,            name='analisis'),
    path('reportes/',              views.reportes,            name='reportes'),
    path('agregar/',               views.agregar,             name='agregar'),
    path('usuarios/',              views.lista_usuarios,      name='usuarios'),
    path('deteccion/',             views.deteccion_imagen,    name='deteccion'),
    path('estadisticas/',          views.estadisticas,        name='estadisticas'),
    path('productos/',             views.productos,           name='productos'),
    path('calendario/',            views.calendario,          name='calendario'),
]
