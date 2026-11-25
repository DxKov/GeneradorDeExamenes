from django.db import models


class Materia(models.Model):
    clave = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return f"{self.clave} - {self.nombre}"


class Tema(models.Model):
    materia = models.ForeignKey(Materia, on_delete=models.CASCADE, related_name='temas')
    nombre = models.CharField(max_length=150)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return f"{self.materia.clave} | {self.nombre}"


class Pregunta(models.Model):
    TIPO_CHOICES = [
        ('OM', 'Opción Múltiple'),
        ('VF', 'Verdadero / Falso'),
    ]
    DIFICULTAD_CHOICES = [
        ('FACIL', 'Fácil'),
        ('MEDIO', 'Medio'),
        ('DIFICIL', 'Difícil'),
    ]

    tema = models.ForeignKey(Tema, on_delete=models.CASCADE, related_name='preguntas')
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES, default='OM')
    dificultad = models.CharField(max_length=10, choices=DIFICULTAD_CHOICES, default='MEDIO')
    enunciado = models.TextField()
    puntaje = models.DecimalField(max_digits=5, decimal_places=2, default=1.00)
    activa = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.get_tipo_display()}] {self.enunciado[:60]}"


class Opcion(models.Model):
    pregunta = models.ForeignKey(Pregunta, on_delete=models.CASCADE, related_name='opciones')
    texto_opcion = models.TextField()
    es_correcta = models.BooleanField(default=False)

    def __str__(self):
        marca = "✔" if self.es_correcta else "✘"
        return f"{marca} {self.texto_opcion[:40]}"


class Examen(models.Model):
    materia = models.ForeignKey(Materia, on_delete=models.PROTECT, related_name='examenes')
    titulo = models.CharField(max_length=200)
    fecha_aplicacion = models.DateField(blank=True, null=True)
    instrucciones = models.TextField(blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.titulo} ({self.materia.clave})"


class ExamenPregunta(models.Model):
    examen = models.ForeignKey(Examen, on_delete=models.CASCADE, related_name='reactivos')
    pregunta = models.ForeignKey(Pregunta, on_delete=models.PROTECT)
    orden_pregunta = models.PositiveIntegerField()
    orden_opciones_json = models.JSONField()  # Lista ordenada de IDs de Opcion tras aleatorizar
    letra_correcta = models.CharField(max_length=1)  # 'A', 'B', 'C', 'D' o 'V', 'F'

    class Meta:
        ordering = ['orden_pregunta']