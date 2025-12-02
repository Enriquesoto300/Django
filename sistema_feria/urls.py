from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core import views  # Importamos tus vistas directamente
urlpatterns = [
    # 1. Panel de Administración
    path('admin/', admin.site.urls),
    
    # 2. Sistema de Autenticación (Login, Logout, Password Reset)
    # Al incluirlo así, las URLs se llaman simplemente 'login', 'logout', etc.
    path('accounts/', include('django.contrib.auth.urls')),
    
    # 3. Registro de Usuarios (Sign Up)
    path('signup/', views.registro_usuario, name='registro_usuario'),

    # 4. Rutas del Sistema (Home, Proyectos, etc.)
    path('', views.home, name='home'),
    path('registro/', views.registro_proyecto, name='registro_proyecto'),
    path('proyecto/<int:proyecto_id>/', views.detalle_proyecto, name='detalle_proyecto'),
    path('proyecto/<int:proyecto_id>/evaluar/', views.evaluar_proyecto, name='evaluar_proyecto'),
    path('registro-docente/', views.registro_docente, name='registro_docente'),
]

# Configuración para servir archivos (PDFs e Imágenes) en modo desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)