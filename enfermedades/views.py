from rest_framework import viewsets
from django.shortcuts import render, redirect, get_object_or_404
from .models import Enfermedad, Usuario, Reporte
from .serializers import EnfermedadSerializer, UsuarioSerializer, ReporteSerializer
import requests
import random
from datetime import datetime

# ── API REST ──
class EnfermedadViewSet(viewsets.ModelViewSet):
    queryset         = Enfermedad.objects.all()
    serializer_class = EnfermedadSerializer

class UsuarioViewSet(viewsets.ModelViewSet):
    queryset         = Usuario.objects.all()
    serializer_class = UsuarioSerializer

class ReporteViewSet(viewsets.ModelViewSet):
    queryset         = Reporte.objects.all()
    serializer_class = ReporteSerializer

# ── DECORADORES ──
def requiere_login(funcion):
    def wrapper(request, *args, **kwargs):
        if not request.session.get('rol'):
            return redirect('/')
        return funcion(request, *args, **kwargs)
    wrapper.__name__ = funcion.__name__
    return wrapper

def solo_admin(funcion):
    def wrapper(request, *args, **kwargs):
        if request.session.get('rol') != 'admin':
            return redirect('/inicio/')
        return funcion(request, *args, **kwargs)
    wrapper.__name__ = funcion.__name__
    return wrapper

def solo_avanzado_admin(funcion):
    def wrapper(request, *args, **kwargs):
        if request.session.get('rol') not in ['avanzado', 'admin']:
            return redirect('/inicio/')
        return funcion(request, *args, **kwargs)
    wrapper.__name__ = funcion.__name__
    return wrapper

# ── CLIMA REAL ──
def obtener_clima():
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude":  4.3042,
            "longitude": -74.8017,
            "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m,precipitation",
            "hourly": "temperature_2m,precipitation_probability",
            "timezone": "America/Bogota",
            "forecast_days": 1
        }
        response = requests.get(url, params=params, timeout=5)
        data = response.json()
        current = data["current"]
        codigo = current["weather_code"]
        if codigo == 0:
            descripcion = "Despejado ☀️"
            icono = "☀️"
        elif codigo in [1, 2, 3]:
            descripcion = "Parcialmente nublado ⛅"
            icono = "⛅"
        elif codigo in [45, 48]:
            descripcion = "Neblina 🌫️"
            icono = "🌫️"
        elif codigo in [51, 53, 55, 61, 63, 65]:
            descripcion = "Lluvia 🌧️"
            icono = "🌧️"
        elif codigo in [80, 81, 82]:
            descripcion = "Chubascos 🌦️"
            icono = "🌦️"
        else:
            descripcion = "Nublado ☁️"
            icono = "☁️"

        # Alertas segun clima
        alertas = []
        temp = round(current["temperature_2m"])
        humedad = current["relative_humidity_2m"]
        lluvia = current.get("precipitation", 0)

        if humedad > 80:
            alertas.append({
                "tipo": "danger",
                "msg": "⚠️ Humedad muy alta ({}%) — Alto riesgo de hongos en Mango y Platano".format(humedad)
            })
        if temp > 35:
            alertas.append({
                "tipo": "warning",
                "msg": "🔥 Temperatura alta ({}°C) — Riesgo de plagas como Gusano cogollero y Trips".format(temp)
            })
        if lluvia > 0:
            alertas.append({
                "tipo": "info",
                "msg": "🌧️ Lluvia detectada — Revisar cultivos de Mango por Antracnosis"
            })
        if not alertas:
            alertas.append({
                "tipo": "success",
                "msg": "✅ Condiciones normales — Bajo riesgo de enfermedades en los cultivos"
            })

        return {
            "temperatura":  temp,
            "humedad":      humedad,
            "viento":       round(current["wind_speed_10m"]),
            "lluvia":       lluvia,
            "descripcion":  descripcion,
            "icono":        icono,
            "fecha":        datetime.now().strftime("%d de %B de %Y"),
            "hora":         datetime.now().strftime("%I:%M %p"),
            "alertas":      alertas,
        }
    except:
        return {
            "temperatura":  32,
            "humedad":      75,
            "viento":       12,
            "lluvia":       0,
            "descripcion":  "Calido ☀️",
            "icono":        "☀️",
            "fecha":        datetime.now().strftime("%d de %B de %Y"),
            "hora":         datetime.now().strftime("%I:%M %p"),
            "alertas":      [{"tipo": "success", "msg": "✅ Condiciones normales"}],
        }

# ── VISTAS ──
def login_view(request):
    if request.method == 'POST':
        correo = request.POST.get('correo')
        clave  = request.POST.get('clave')
        rol    = request.POST.get('rol')
        if not correo or not clave:
            return render(request, 'login.html', {'error': 'Ingresa correo y contrasena'})
        request.session['rol']    = rol
        request.session['correo'] = correo
        if rol == 'admin':
            return redirect('/usuarios/')
        elif rol == 'avanzado':
            return redirect('/agregar/')
        else:
            return redirect('/inicio/')
    return render(request, 'login.html')

def logout_view(request):
    request.session.flush()
    return redirect('/')

@requiere_login
def index(request):
    enfermedades = Enfermedad.objects.all()
    usuarios     = Usuario.objects.all()
    reportes     = Reporte.objects.all()
    clima        = obtener_clima()
    return render(request, 'index.html', {
        'enfermedades': enfermedades,
        'usuarios':     usuarios,
        'reportes':     reportes,
        'clima':        clima,
    })

@requiere_login
def lista_enfermedades(request):
    q = request.GET.get('q', '')
    tipo = request.GET.get('tipo', '')
    enfermedades = Enfermedad.objects.all()
    if q:
        enfermedades = enfermedades.filter(nombre__icontains=q)
    if tipo:
        enfermedades = enfermedades.filter(tipo=tipo)
    return render(request, 'enfermedades.html', {
        'enfermedades': enfermedades,
        'q': q,
        'tipo': tipo,
    })

@requiere_login
def detalle_enfermedad(request, pk):
    enfermedad = get_object_or_404(Enfermedad, pk=pk)
    relacionadas = Enfermedad.objects.filter(planta=enfermedad.planta).exclude(pk=pk)[:3]
    clima = obtener_clima()
    return render(request, 'detalle.html', {
        'enfermedad':  enfermedad,
        'relacionadas': relacionadas,
        'clima':       clima,
    })

@requiere_login
def analisis(request):
    cultivos = [
        {'icon': '🥭', 'nombre': 'Mango',        'desc': 'Tommy, Azucar, Hilacha'},
        {'icon': '🍋', 'nombre': 'Limon Tahiti',  'desc': 'Principal citrico local'},
        {'icon': '🌾', 'nombre': 'Sorgo',         'desc': 'Cultivo de verano'},
        {'icon': '🌽', 'nombre': 'Maiz',          'desc': 'ICA V-109, criollos'},
        {'icon': '🍅', 'nombre': 'Tomate',        'desc': 'Chonto, Milano, Cherry'},
        {'icon': '🥑', 'nombre': 'Aguacate',      'desc': 'Hass, Papelillo'},
        {'icon': '🍌', 'nombre': 'Platano',       'desc': 'Dominico, Harton'},
        {'icon': '🌿', 'nombre': 'Yuca',          'desc': 'ICA Costena, criolla'},
    ]
    resultado = None
    if request.method == 'POST':
        cultivo  = request.POST.get('cultivo', 'Mango')
        sintomas = request.POST.get('sintomas', '')
        enfs_rel = Enfermedad.objects.filter(planta__icontains=cultivo.split()[0])
        if not enfs_rel:
            enfs_rel = Enfermedad.objects.all()[:2]
        resultados = []
        prob_base = random.randint(78, 95)
        for i, e in enumerate(enfs_rel[:3]):
            prob = max(prob_base - (i * random.randint(18, 28)), 10)
            resultados.append({'enfermedad': e, 'prob': prob})
        Reporte.objects.create(
            titulo    = f'Analisis {cultivo} - Girardot',
            cultivo   = cultivo,
            sintomas  = sintomas,
            resultado = resultados[0]['enfermedad'].nombre if resultados else 'Sin resultado',
        )
        resultado = {'cultivo': cultivo, 'sintomas': sintomas, 'resultados': resultados}
    return render(request, 'analisis.html', {
        'cultivos': cultivos,
        'resultado': resultado,
    })

@requiere_login
def reportes(request):
    reportes = Reporte.objects.all().order_by('-fecha')
    return render(request, 'reportes.html', {'reportes': reportes})

@solo_avanzado_admin
def agregar(request):
    if request.method == 'POST':
        Enfermedad.objects.create(
            nombre      = request.POST.get('nombre'),
            planta      = request.POST.get('planta'),
            tipo        = request.POST.get('tipo'),
            severidad   = request.POST.get('severidad'),
            descripcion = request.POST.get('descripcion'),
            causas      = request.POST.get('causas', ''),
            soluciones  = request.POST.get('soluciones', ''),
            productos   = request.POST.get('productos', ''),
        )
        return redirect('/enfermedades/')
    return render(request, 'agregar.html')

@solo_admin
def lista_usuarios(request):
    usuarios = Usuario.objects.all()
    return render(request, 'usuarios.html', {'usuarios': usuarios})

@requiere_login
def deteccion_imagen(request):
    resultado = None
    cultivos = [
        {'icon': '🥭', 'nombre': 'Mango'},
        {'icon': '🍋', 'nombre': 'Limon Tahiti'},
        {'icon': '🌾', 'nombre': 'Sorgo'},
        {'icon': '🌽', 'nombre': 'Maiz'},
        {'icon': '🍅', 'nombre': 'Tomate'},
        {'icon': '🥑', 'nombre': 'Aguacate'},
        {'icon': '🍌', 'nombre': 'Platano'},
        {'icon': '🌿', 'nombre': 'Yuca'},
    ]
    if request.method == 'POST' and request.FILES.get('imagen'):
        cultivo = request.POST.get('cultivo', 'Mango')
        imagen  = request.FILES['imagen']
        enfs_rel = Enfermedad.objects.filter(planta__icontains=cultivo.split()[0])
        if not enfs_rel:
            enfs_rel = Enfermedad.objects.all()[:2]
        resultados = []
        prob_base = random.randint(78, 95)
        for i, e in enumerate(enfs_rel[:3]):
            prob = max(prob_base - (i * random.randint(18, 28)), 10)
            resultados.append({'enfermedad': e, 'prob': prob})
        Reporte.objects.create(
            titulo    = f'Analisis imagen - {cultivo}',
            cultivo   = cultivo,
            sintomas  = 'Imagen cargada',
            resultado = resultados[0]['enfermedad'].nombre if resultados else 'Sin resultado',
        )
        resultado = {'cultivo': cultivo, 'imagen': imagen.name, 'resultados': resultados}
    return render(request, 'deteccion.html', {'cultivos': cultivos, 'resultado': resultado})

@requiere_login
def estadisticas(request):
    enfermedades  = Enfermedad.objects.all()
    total_hongos  = enfermedades.filter(tipo='Hongo').count()
    total_plagas  = enfermedades.filter(tipo='Plaga').count()
    total_virus   = enfermedades.filter(tipo='Virus').count()
    total_graves  = enfermedades.filter(severidad='Grave').count()
    total_mod     = enfermedades.filter(severidad='Moderado').count()
    total_rep     = Reporte.objects.count()
    return render(request, 'estadisticas.html', {
        'enfermedades':  enfermedades,
        'total_hongos':  total_hongos,
        'total_plagas':  total_plagas,
        'total_virus':   total_virus,
        'total_graves':  total_graves,
        'total_mod':     total_mod,
        'total_rep':     total_rep,
    })

@requiere_login
def productos(request):
    lista_productos = [
        {'nombre':'Mancozeb 80%',   'tipo':'Fungicida', 'uso':'Hongo', 'cultivos':'Mango, Tomate, Platano', 'dosis':'2-3 g/L agua', 'frecuencia':'Cada 15 dias en lluvia', 'precio':'$25.000 - $40.000 x kg', 'marca':'Varios'},
        {'nombre':'Carbendazim',    'tipo':'Fungicida', 'uso':'Hongo', 'cultivos':'Mango, Aguacate',        'dosis':'1 ml/L agua',  'frecuencia':'Cada 21 dias',           'precio':'$30.000 - $50.000 x L',  'marca':'Varios'},
        {'nombre':'Propiconazol',   'tipo':'Fungicida', 'uso':'Hongo', 'cultivos':'Platano, Sorgo',         'dosis':'0.5 ml/L agua','frecuencia':'Cada 21 dias',           'precio':'$45.000 - $70.000 x L',  'marca':'Tilt'},
        {'nombre':'Clorotalonil',   'tipo':'Fungicida', 'uso':'Hongo', 'cultivos':'Tomate, Mango',          'dosis':'2 ml/L agua',  'frecuencia':'Cada 14 dias',           'precio':'$20.000 - $35.000 x L',  'marca':'Varios'},
        {'nombre':'Spinosad',       'tipo':'Insecticida','uso':'Plaga','cultivos':'Limon, Maiz, Mango',     'dosis':'0.5 ml/L agua','frecuencia':'Cada 7-14 dias',         'precio':'$80.000 - $120.000 x L', 'marca':'Success'},
        {'nombre':'Abamectina',     'tipo':'Insecticida','uso':'Plaga','cultivos':'Limon Tahiti',           'dosis':'0.3 ml/L agua','frecuencia':'Cada 14 dias',           'precio':'$60.000 - $90.000 x L',  'marca':'Vertimec'},
        {'nombre':'Clorpyrifos',    'tipo':'Insecticida','uso':'Plaga','cultivos':'Maiz, Sorgo',            'dosis':'2 ml/L agua',  'frecuencia':'Segun monitoreo',        'precio':'$25.000 - $40.000 x L',  'marca':'Varios'},
        {'nombre':'Imidacloprid',   'tipo':'Insecticida','uso':'Virus','cultivos':'Yuca',                   'dosis':'0.5 ml/L agua','frecuencia':'Preventivo',             'precio':'$35.000 - $55.000 x L',  'marca':'Confidor'},
        {'nombre':'Fosetil-Al',     'tipo':'Fungicida', 'uso':'Hongo', 'cultivos':'Aguacate',               'dosis':'2-3 g/L agua', 'frecuencia':'Cada 21 dias',           'precio':'$40.000 - $60.000 x kg', 'marca':'Aliette'},
        {'nombre':'Metalaxil+Mancozeb','tipo':'Fungicida','uso':'Hongo','cultivos':'Tomate, Aguacate',      'dosis':'2.5 g/L agua', 'frecuencia':'Cada 14-21 dias',        'precio':'$35.000 - $55.000 x kg', 'marca':'Ridomil'},
    ]
    return render(request, 'productos.html', {'productos': lista_productos})

@requiere_login
def calendario(request):
    meses = [
        {'mes':'Enero',     'lluvias':'Baja',  'riesgo':'Bajo',   'icon':'☀️',  'cultivos':'Cosecha Mango, siembra Maiz'},
        {'mes':'Febrero',   'lluvias':'Baja',  'riesgo':'Bajo',   'icon':'☀️',  'cultivos':'Cosecha Mango, mantenimiento Limon'},
        {'mes':'Marzo',     'lluvias':'Media', 'riesgo':'Medio',  'icon':'⛅',  'cultivos':'Inicio siembra Sorgo, Tomate'},
        {'mes':'Abril',     'lluvias':'Alta',  'riesgo':'Alto',   'icon':'🌧️', 'cultivos':'Vigilar Antracnosis en Mango'},
        {'mes':'Mayo',      'lluvias':'Alta',  'riesgo':'Alto',   'icon':'🌧️', 'cultivos':'Vigilar Sigatoka en Platano'},
        {'mes':'Junio',     'lluvias':'Media', 'riesgo':'Medio',  'icon':'⛅',  'cultivos':'Cosecha Sorgo, siembra Yuca'},
        {'mes':'Julio',     'lluvias':'Baja',  'riesgo':'Bajo',   'icon':'☀️',  'cultivos':'Mantenimiento general'},
        {'mes':'Agosto',    'lluvias':'Baja',  'riesgo':'Bajo',   'icon':'☀️',  'cultivos':'Siembra Maiz segunda cosecha'},
        {'mes':'Septiembre','lluvias':'Media', 'riesgo':'Medio',  'icon':'⛅',  'cultivos':'Vigilar Gusano cogollero en Maiz'},
        {'mes':'Octubre',   'lluvias':'Alta',  'riesgo':'Alto',   'icon':'🌧️', 'cultivos':'Vigilar hongos en todos los cultivos'},
        {'mes':'Noviembre', 'lluvias':'Alta',  'riesgo':'Alto',   'icon':'🌧️', 'cultivos':'Maxima vigilancia enfermedades'},
        {'mes':'Diciembre', 'lluvias':'Media', 'riesgo':'Medio',  'icon':'⛅',  'cultivos':'Preparacion suelos, cosecha final'},
    ]
    mes_actual = datetime.now().month - 1
    return render(request, 'calendario.html', {
        'meses':      meses,
        'mes_actual': mes_actual,
    })
