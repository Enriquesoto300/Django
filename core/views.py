import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.forms import formset_factory
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.models import User, Group
from django.db.models import Avg, Q # <--- Agregamos Q para búsquedas avanzadas

# Importamos todos los formularios y modelos necesarios
from .forms import (
    RegistroProyectoForm, IntegranteExtraForm, EvaluacionForm, 
    RegistroAlumnoForm, RegistroDocenteForm, SubirArchivosForm
)
from .models import Alumnos, Proyectos, Ferias, ProyectosAlumnos, Profesores, Evaluaciones

# --- VISTA 1: INICIO CON BÚSQUEDA ---
def home(request):
    query = request.GET.get('q') # Obtenemos el texto del buscador
    
    if query:
        # Si hay texto, filtramos por nombre O por descripción
        proyectos = Proyectos.objects.filter(
            Q(nombre_proyecto__icontains=query) | 
            Q(descripcion__icontains=query)
        )
    else:
        # Si no hay búsqueda, mostramos todo
        proyectos = Proyectos.objects.all()
        
    return render(request, 'core/home.html', {
        'proyectos': proyectos, 
        'query': query # Pasamos lo que escribió para mantenerlo en la cajita
    })

# --- VISTA 2: DETALLE DEL PROYECTO ---
def detalle_proyecto(request, proyecto_id):
    proyecto = get_object_or_404(Proyectos, pk=proyecto_id)
    es_juez = False
    es_propietario = False
    archivo_form = None
    
    # Banderas para controlar el estado de la evaluación
    ya_evaluo = False
    cupo_lleno = False

    if request.user.is_authenticated:
        # 1. Verificar si es Juez
        es_juez = request.user.groups.filter(name='Jueces').exists()
        
        if es_juez:
            # A) Checar si ESTE juez ya evaluó este proyecto
            ya_evaluo = Evaluaciones.objects.filter(
                proyecto=proyecto, 
                evaluador_usuario_id=request.user.id
            ).exists()
            
            # B) Checar si ya llegamos al límite de 3 jueces
            conteo_evaluaciones = Evaluaciones.objects.filter(proyecto=proyecto).count()
            if conteo_evaluaciones >= 3:
                cupo_lleno = True

        # 2. Verificar si es Propietario (Alumno del equipo)
        try:
            alumno = Alumnos.objects.get(user_id=request.user.id)
            if ProyectosAlumnos.objects.filter(proyecto=proyecto, alumno=alumno).exists():
                es_propietario = True
        except Alumnos.DoesNotExist:
            pass
    
    # 3. Procesar Subida de Archivos (Solo si es propietario)
    if request.method == 'POST' and es_propietario:
        archivo_form = SubirArchivosForm(request.POST, request.FILES, instance=proyecto)
        if archivo_form.is_valid():
            archivo_form.save()
            return redirect('detalle_proyecto', proyecto_id=proyecto.proyecto_id)
    else:
        # Carga el formulario con los archivos actuales si existen
        archivo_form = SubirArchivosForm(instance=proyecto)

    return render(request, 'core/detalle_proyecto.html', {
        'proyecto': proyecto,
        'es_juez': es_juez,
        'es_propietario': es_propietario,
        'archivo_form': archivo_form,
        'ya_evaluo': ya_evaluo,
        'cupo_lleno': cupo_lleno
    })

# --- FUNCIÓN AUXILIAR PARA HORARIOS ---
def encontrar_horario_disponible(feria_activa):
    aulas = [f"Aula {i}" for i in range(1, 14)] 
    aulas.append("Auditorio")

    fecha_base = datetime.date.today() + datetime.timedelta(days=1)
    hora_inicio = datetime.time(9, 30)
    hora_fin = datetime.time(14, 00)
    duracion_slot = datetime.timedelta(minutes=15)

    for aula in aulas:
        tiempo_actual = datetime.datetime.combine(fecha_base, hora_inicio)
        limite = datetime.datetime.combine(fecha_base, hora_fin)

        while tiempo_actual < limite:
            ocupado = Proyectos.objects.filter(
                aula_asignada=aula,
                fecha_hora_presentacion=tiempo_actual
            ).exists()

            if not ocupado:
                return aula, tiempo_actual
            
            tiempo_actual += duracion_slot

    return None, None

# --- VISTA 3: REGISTRO DE PROYECTO ---
@login_required
def registro_proyecto(request):
    EquipoFormSet = formset_factory(IntegranteExtraForm, extra=7)
    
    try:
        alumno_lider = Alumnos.objects.get(user_id=request.user.id)
    except Alumnos.DoesNotExist:
        return render(request, 'core/home.html', {'error': 'Debes ser un alumno registrado.'})

    if request.method == 'POST':
        form = RegistroProyectoForm(request.POST, request.FILES)
        formset = EquipoFormSet(request.POST, prefix='equipo')

        if form.is_valid() and formset.is_valid():
            proyecto = form.save(commit=False)
            feria_activa = Ferias.objects.first()
            if feria_activa: proyecto.feria = feria_activa
            
            # Asignación de Horarios
            modalidad = form.cleaned_data['modalidad']
            if modalidad == 'Presentacion Oral':
                aula, horario = encontrar_horario_disponible(feria_activa)
                if aula is None:
                    return render(request, 'core/home.html', {'error': 'Cupo lleno para orales.'})
                proyecto.aula_asignada = aula
                proyecto.fecha_hora_presentacion = horario
            else:
                proyecto.aula_asignada = "Área de Stands / Explanada"
                fecha_feria = datetime.date.today() + datetime.timedelta(days=1)
                proyecto.fecha_hora_presentacion = datetime.datetime.combine(fecha_feria, datetime.time(9, 0))

            proyecto.profesor = form.cleaned_data['profesor_asesor']
            proyecto.materia = form.cleaned_data['materia_relacionada']
            proyecto.telefono_contacto = form.cleaned_data['telefono_lider']
            proyecto.save()

            try:
                ProyectosAlumnos.objects.create(proyecto=proyecto, alumno=alumno_lider)
            except:
                pass 

            for integrante_form in formset:
                if integrante_form.cleaned_data.get('primer_nombre'):
                    data = integrante_form.cleaned_data
                    alumno_extra, _ = Alumnos.objects.get_or_create(
                        matricula=data['matricula'],
                        defaults={
                            'primer_nombre': data['primer_nombre'],
                            'segundo_nombre': data['segundo_nombre'],
                            'apellido_paterno': data['apellido_paterno'],
                            'apellido_materno': data['apellido_materno'],
                            'carrera': data['carrera'],
                            'genero': data['genero']
                        }
                    )
                    try:
                        ProyectosAlumnos.objects.create(proyecto=proyecto, alumno=alumno_extra)
                    except:
                        pass
            return redirect('home')
    else:
        form = RegistroProyectoForm()
        formset = EquipoFormSet(prefix='equipo')

    return render(request, 'core/registro_proyecto.html', {'form': form, 'formset': formset})

# --- VISTA 4: EVALUAR PROYECTO (CORREGIDA) ---
@login_required
def evaluar_proyecto(request, proyecto_id):
    # 1. Seguridad: Solo Jueces pueden entrar
    if not request.user.groups.filter(name='Jueces').exists():
        return redirect('detalle_proyecto', proyecto_id=proyecto_id)

    proyecto = get_object_or_404(Proyectos, pk=proyecto_id)

    # 2. Seguridad CRÍTICA: Evitar Doble Voto
    # Si este juez ya tiene una evaluación registrada para este proyecto, LO SACAMOS.
    if Evaluaciones.objects.filter(proyecto=proyecto, evaluador_usuario_id=request.user.id).exists():
        return redirect('detalle_proyecto', proyecto_id=proyecto_id)

    # 3. Seguridad: Límite de 3 Jueces
    # Si ya hay 3 o más evaluaciones, cerramos la puerta.
    if Evaluaciones.objects.filter(proyecto=proyecto).count() >= 3:
        return redirect('detalle_proyecto', proyecto_id=proyecto_id)

    if request.method == 'POST':
        form = EvaluacionForm(request.POST)
        if form.is_valid():
            evaluacion = form.save(commit=False)
            evaluacion.proyecto = proyecto
            evaluacion.evaluador_usuario_id = request.user.id
            
            suma = (
                evaluacion.rubrica_tiempo + evaluacion.rubrica_fluidez + 
                evaluacion.rubrica_metodologia + evaluacion.rubrica_resultados + 
                evaluacion.rubrica_claridad + evaluacion.rubrica_preguntas + 
                evaluacion.rubrica_ingles
            )
            evaluacion.puntaje_total = suma / 7.0
            evaluacion.save()
            
            return redirect('detalle_proyecto', proyecto_id=proyecto.proyecto_id)
    else:
        form = EvaluacionForm()

    return render(request, 'core/evaluar_proyecto.html', {'form': form, 'proyecto': proyecto})

# --- VISTA 5: REGISTRO ALUMNOS (SIGN UP) ---
def registro_usuario(request):
    if request.method == 'POST':
        form = RegistroAlumnoForm(request.POST)
        if form.is_valid():
            user = form.save()
            Alumnos.objects.get_or_create(
                matricula=form.cleaned_data['matricula'],
                defaults={
                    'primer_nombre': form.cleaned_data['primer_nombre'],
                    'segundo_nombre': form.cleaned_data['segundo_nombre'],
                    'apellido_paterno': form.cleaned_data['apellido_paterno'],
                    'apellido_materno': form.cleaned_data['apellido_materno'],
                    'carrera': form.cleaned_data['carrera'],
                    'genero': form.cleaned_data['genero'],
                    'user_id': user.id,
                    'email': form.cleaned_data['email']
                }
            )
            login(request, user)
            return redirect('home')
    else:
        form = RegistroAlumnoForm()
    return render(request, 'registration/registro_usuario.html', {'form': form})

# --- VISTA 6: REGISTRO DOCENTES (JUECES) ---
def registro_docente(request):
    if request.method == 'POST':
        form = RegistroDocenteForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            profe_real = Profesores.objects.get(empleado_id=data['empleado_id'])
            
            nuevo_usuario = User.objects.create_user(
                username=str(data['empleado_id']), 
                email=data['email'],
                password=data['password_1']
            )
            nuevo_usuario.first_name = profe_real.primer_nombre
            nuevo_usuario.last_name = profe_real.apellido_paterno
            nuevo_usuario.save()

            grupo_jueces, _ = Group.objects.get_or_create(name='Jueces')
            nuevo_usuario.groups.add(grupo_jueces)
            
            login(request, nuevo_usuario)
            return redirect('home')
    else:
        form = RegistroDocenteForm()
    return render(request, 'registration/registro_docente.html', {'form': form})