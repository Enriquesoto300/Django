# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Alumnos(models.Model):
    alumno_id = models.AutoField(primary_key=True)
    matricula = models.CharField(unique=True, max_length=20)
    primer_nombre = models.CharField(max_length=50)
    segundo_nombre = models.CharField(max_length=50, blank=True, null=True)
    apellido_paterno = models.CharField(max_length=50)
    apellido_materno = models.CharField(max_length=50, blank=True, null=True)
    genero = models.CharField(max_length=1, blank=True, null=True)
    carrera = models.ForeignKey('Carreras', models.DO_NOTHING)
    user_id = models.IntegerField(blank=True, null=True, unique=True)
    email = models.CharField(max_length=100, blank=True, null=True)
    class Meta:
        managed = False
        db_table = 'alumnos'
    
    def __str__(self):
        return f"{self.primer_nombre} {self.apellido_paterno}"

class Carreras(models.Model):
    carrera_id = models.AutoField(primary_key=True)
    carrera_nombre = models.CharField(max_length=100)
    carrera_codigo = models.CharField(unique=True, max_length=10)
    

    class Meta:
        managed = False
        db_table = 'carreras'
    def __str__(self):
        return self.carrera_nombre

from django.db import models

# ... (Otros modelos anteriores como Alumnos, Proyectos, Ferias se asumen existentes) ...

class Evaluaciones(models.Model):
    evaluacion_id = models.AutoField(primary_key=True)
    proyecto = models.ForeignKey('Proyectos', models.DO_NOTHING)
    
    # --- CAMBIO REALIZADO ---
    # Eliminamos la línea: evaluador_usuario = models.ForeignKey('Usuarios', models.DO_NOTHING)
    # Conservamos solo el IntegerField para permitir guardar el ID del usuario de Django sin conflictos.
    evaluador_usuario_id = models.IntegerField(db_column='evaluador_usuario_id')
    # ------------------------

    comentarios = models.TextField(blank=True, null=True)
    fecha_evaluacion = models.DateTimeField(blank=True, null=True)
    rubrica_tiempo = models.IntegerField(blank=True, null=True)
    rubrica_fluidez = models.IntegerField(blank=True, null=True)
    rubrica_metodologia = models.IntegerField(blank=True, null=True)
    rubrica_resultados = models.IntegerField(blank=True, null=True)
    rubrica_claridad = models.IntegerField(blank=True, null=True)
    rubrica_preguntas = models.IntegerField(blank=True, null=True)
    rubrica_ingles = models.IntegerField(blank=True, null=True)
    confirmacion_etica = models.IntegerField(blank=True, null=True)
    puntaje_total = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'evaluaciones'
        # Actualizamos el unique_together para usar el nombre del campo entero 'evaluador_usuario_id'
        unique_together = (('proyecto', 'evaluador_usuario_id'),)


class Ferias(models.Model):
    feria_id = models.AutoField(primary_key=True)
    nombre_feria = models.CharField(max_length=100)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    cuatrimestre = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ferias'
    def __str__(self):
        return self.nombre_feria

class Materias(models.Model):
    materia_id = models.AutoField(primary_key=True)
    materia_nombre = models.CharField(max_length=100)
    carrera = models.ForeignKey(Carreras, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'materias'
    def __str__(self):
        return self.materia_nombre

class Personaladministrativo(models.Model):
    personal_id = models.AutoField(primary_key=True)
    empleado_id = models.IntegerField(unique=True)
    primer_nombre = models.CharField(max_length=50)
    segundo_nombre = models.CharField(max_length=50, blank=True, null=True)
    apellido_paterno = models.CharField(max_length=75)
    apellido_materno = models.CharField(max_length=75, blank=True, null=True)
    cargo = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'personaladministrativo'


class Profesores(models.Model):
    profesor_id = models.AutoField(primary_key=True)
    empleado_id = models.IntegerField(unique=True)
    primer_nombre = models.CharField(max_length=50)
    segundo_nombre = models.CharField(max_length=50, blank=True, null=True)
    apellido_paterno = models.CharField(max_length=75)
    apellido_materno = models.CharField(max_length=75, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'profesores'

    def __str__(self):
        # El .strip() elimina espacios extra al final si no hay apellido materno
        materno = self.apellido_materno or ""
        return f"{self.primer_nombre} {self.apellido_paterno} {materno}".strip()
class ProfesoresMaterias(models.Model):
    pk = models.CompositePrimaryKey('profesor_id', 'materia_id')
    profesor = models.ForeignKey(Profesores, models.DO_NOTHING)
    materia = models.ForeignKey(Materias, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'profesores_materias'
    def __str__(self):
        return f"{self.profesor.primer_nombre} {self.profesor.apellido_paterno} {self.profesor.apellido_materno}"

class Proyectos(models.Model):
    proyecto_id = models.AutoField(primary_key=True)
    nombre_proyecto = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True, null=True)
    
    # Relaciones (Foreign Keys)
    feria = models.ForeignKey(Ferias, models.DO_NOTHING)
    materia = models.ForeignKey(Materias, models.DO_NOTHING)
    profesor = models.ForeignKey(Profesores, models.DO_NOTHING)
    
    calificacion_final = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    modalidad = models.CharField(max_length=19)
    telefono_contacto = models.CharField(max_length=20)
    
    
    archivo_resumen = models.FileField(
        upload_to='resumenes/', 
        max_length=255, 
        blank=True, 
        null=True
    )
    
    archivo_presentacion = models.FileField(
        upload_to='presentaciones/', 
        max_length=255, 
        blank=True, 
        null=True
    )
    
    aula_asignada = models.CharField(max_length=50, blank=True, null=True)
    fecha_hora_presentacion = models.DateTimeField(blank=True, null=True)

    class Meta:
        # Recomendación: Cambia esto a True si quieres que Django administre la tabla
        managed = False 
        db_table = 'proyectos'

class ProyectosAlumnos(models.Model):
    pk = models.CompositePrimaryKey('proyecto_id', 'alumno_id')
    proyecto = models.ForeignKey(Proyectos, models.DO_NOTHING)
    alumno = models.ForeignKey(Alumnos, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'proyectos_alumnos'


class Usuarios(models.Model):
    usuario_id = models.AutoField(primary_key=True)
    email = models.CharField(unique=True, max_length=100)
    password_hash = models.CharField(max_length=255)
    tipo = models.CharField(max_length=14)
    alumno = models.OneToOneField(Alumnos, models.DO_NOTHING, blank=True, null=True)
    profesor = models.OneToOneField(Profesores, models.DO_NOTHING, blank=True, null=True)
    personal = models.OneToOneField(Personaladministrativo, models.DO_NOTHING, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'usuarios'