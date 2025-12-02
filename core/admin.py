from django.contrib import admin
# Importamos tus modelos (tablas) desde models.py
from .models import (
    Alumnos,
    Carreras,
    Evaluaciones,
    Ferias,
    Materias,
    Personaladministrativo, # Revisa si en models.py está escrito igual
    Profesores,
    Proyectos,
    Usuarios
)

# Esto hace que aparezcan en el panel
admin.site.register(Alumnos)
admin.site.register(Carreras)
admin.site.register(Evaluaciones)
admin.site.register(Ferias)
admin.site.register(Materias)
admin.site.register(Personaladministrativo)
admin.site.register(Profesores)
admin.site.register(Proyectos)
admin.site.register(Usuarios)