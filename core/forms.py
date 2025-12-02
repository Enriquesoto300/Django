from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User, Group
from .models import Proyectos, Alumnos, Profesores, Materias, Ferias, Evaluaciones

# Opciones fijas para la modalidad
MODALIDAD_CHOICES = [
    ('', 'Seleccione una modalidad...'),
    ('Presentacion Oral', 'Presentación Oral'),
    ('Maqueta o Prototipo', 'Maqueta o Prototipo'),
    ('Cartel', 'Cartel'),
]

# --- 1. FORMULARIO DE PROYECTO ---
class RegistroProyectoForm(forms.ModelForm):
    telefono_lider = forms.CharField(label="Teléfono de Contacto", max_length=20, widget=forms.TextInput(attrs={'class': 'form-control'}))
    profesor_asesor = forms.ModelChoiceField(queryset=Profesores.objects.all(), label="Profesor Asesor", widget=forms.Select(attrs={'class': 'form-select'}))
    materia_relacionada = forms.ModelChoiceField(queryset=Materias.objects.all(), label="Materia / Curso", widget=forms.Select(attrs={'class': 'form-select'}))
    modalidad = forms.ChoiceField(choices=MODALIDAD_CHOICES, widget=forms.Select(attrs={'class': 'form-select'}))

    class Meta:
        model = Proyectos
        fields = ['nombre_proyecto', 'descripcion', 'modalidad', 'archivo_resumen', 'archivo_presentacion']
        widgets = {
            'nombre_proyecto': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Sistema de Riego Automatizado'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'archivo_resumen': forms.FileInput(attrs={'class': 'form-control'}),
            'archivo_presentacion': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Hacemos los archivos opcionales en el registro inicial
        self.fields['archivo_resumen'].required = False
        self.fields['archivo_presentacion'].required = False

# --- 2. FORMULARIO PARA INTEGRANTES EXTRA ---
class IntegranteExtraForm(forms.Form):
    matricula = forms.CharField(label="Matrícula", required=False, max_length=20, widget=forms.TextInput(attrs={'class': 'form-control'}))
    primer_nombre = forms.CharField(label="Primer Nombre", required=False, max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}))
    segundo_nombre = forms.CharField(label="Segundo Nombre", required=False, max_length=50, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '(Opcional)'}))
    apellido_paterno = forms.CharField(label="Apellido Paterno", required=False, max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}))
    apellido_materno = forms.CharField(label="Apellido Materno", required=False, max_length=50, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '(Opcional)'}))
    carrera = forms.ModelChoiceField(queryset=None, label="Carrera", required=False, widget=forms.Select(attrs={'class': 'form-select'}))
    genero = forms.ChoiceField(label="Género", required=False, choices=[('H', 'Hombre'), ('M', 'Mujer'), ('O', 'Otro')], widget=forms.Select(attrs={'class': 'form-select'}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import Carreras
        self.fields['carrera'].queryset = Carreras.objects.all()

# --- 3. FORMULARIO DE EVALUACIÓN ---
class EvaluacionForm(forms.ModelForm):
    confirmacion_etica = forms.BooleanField(
        label='Declaración de Ética (Fair Evaluation)',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        required=True,
        error_messages={'required': 'Debe aceptar la declaración ética para continuar.'}
    )

    class Meta:
        model = Evaluaciones
        fields = ['rubrica_tiempo', 'rubrica_fluidez', 'rubrica_metodologia', 'rubrica_resultados', 'rubrica_claridad', 'rubrica_preguntas', 'rubrica_ingles', 'comentarios', 'confirmacion_etica']
        labels = {
            'rubrica_tiempo': '1. Manejo del Tiempo (Time Management)',
            'rubrica_fluidez': '2. Fluidez y Nivel Técnico (Fluency)',
            'rubrica_metodologia': '3. Explicación de Metodología',
            'rubrica_resultados': '4. Presentación de Resultados (Tablas/Figuras)',
            'rubrica_claridad': '5. Claridad y Consistencia',
            'rubrica_preguntas': '6. Facilidad para Responder Preguntas',
            'rubrica_ingles': '7. Abstract en Inglés (English Abstract)',
            'comentarios': 'Retroalimentación / Comentarios Generales'
        }
        widgets = {
            'comentarios': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        campos_rubrica = ['rubrica_tiempo', 'rubrica_fluidez', 'rubrica_metodologia', 'rubrica_resultados', 'rubrica_claridad', 'rubrica_preguntas', 'rubrica_ingles']
        for campo in campos_rubrica:
            self.fields[campo].widget.attrs.update({'class': 'form-control', 'min': 1, 'max': 10, 'type': 'number'})

# --- 4. FORMULARIO DE REGISTRO DE ALUMNOS (SIGN UP) ---
class RegistroAlumnoForm(UserCreationForm):
    password1 = forms.CharField(
        label="Contraseña",
        strip=False, 
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'autocomplete': 'new-password'})
    )
    password2 = forms.CharField(
        label="Confirmar Contraseña",
        strip=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'autocomplete': 'new-password'})
    )

    matricula = forms.CharField(label="Matrícula", max_length=20, widget=forms.TextInput(attrs={'class': 'form-control'}))
    primer_nombre = forms.CharField(label="Primer Nombre", max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}))
    segundo_nombre = forms.CharField(label="Segundo Nombre", required=False, max_length=50, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '(Opcional)'}))
    apellido_paterno = forms.CharField(label="Apellido Paterno", max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}))
    apellido_materno = forms.CharField(label="Apellido Materno", required=False, max_length=50, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '(Opcional)'}))
    carrera = forms.ModelChoiceField(queryset=None, label="Carrera", widget=forms.Select(attrs={'class': 'form-select'}))
    genero = forms.ChoiceField(label="Género", choices=[('H', 'Hombre'), ('M', 'Mujer'), ('O', 'Otro')], widget=forms.Select(attrs={'class': 'form-select'}))
    email = forms.EmailField(label="Correo Institucional", widget=forms.EmailInput(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ['username', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import Carreras
        self.fields['carrera'].queryset = Carreras.objects.all()
        self.fields['username'].widget.attrs.update({'class': 'form-control'})

# --- 5. FORMULARIO DE REGISTRO DE DOCENTES (JUECES) ---
class RegistroDocenteForm(forms.Form):
    empleado_id = forms.IntegerField(
        label="Número de Empleado", 
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    email = forms.EmailField(
        label="Correo Institucional", 
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    password_1 = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'autocomplete': 'new-password'})
    )
    password_2 = forms.CharField(
        label="Confirmar Contraseña",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'autocomplete': 'new-password'})
    )

    def clean_empleado_id(self):
        id_ingresado = self.cleaned_data['empleado_id']
        if not Profesores.objects.filter(empleado_id=id_ingresado).exists():
            raise forms.ValidationError("Este número de empleado no está registrado en la nómina docente.")
        return id_ingresado

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("password_1")
        p2 = cleaned_data.get("password_2")
        if p1 and p2 and p1 != p2:
            self.add_error('password_2', "Las contraseñas no coinciden.")

# --- 6. NUEVO FORMULARIO PARA SUBIR ARCHIVOS (POST-REGISTRO) ---
class SubirArchivosForm(forms.ModelForm):
    class Meta:
        model = Proyectos
        fields = ['archivo_resumen', 'archivo_presentacion']
        widgets = {
            'archivo_resumen': forms.FileInput(attrs={'class': 'form-control form-control-sm'}),
            'archivo_presentacion': forms.FileInput(attrs={'class': 'form-control form-control-sm'}),
        }