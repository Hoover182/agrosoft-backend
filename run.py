import subprocess
import webbrowser
import time
import os

# Abrir el navegador automaticamente
def abrir_navegador():
    time.sleep(2)
    webbrowser.open("http://127.0.0.1:8000/")
    print("Navegador abierto!")

# Abrir navegador en hilo separado
import threading
t = threading.Thread(target=abrir_navegador)
t.start()

# Correr el servidor Django
os.system("python manage.py runserver")
