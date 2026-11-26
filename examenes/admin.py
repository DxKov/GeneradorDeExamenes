from django.contrib import admin
from .models import Materia, Pregunta, Opcion, Examen, ExamenPregunta


@admin.register(Materia)
class MateriaAdmin(admin.ModelAdmin):
    list_display = ('clave', 'nombre')
    search_fields = ('clave', 'nombre')


class OpcionInline(admin.TabularInline):
    model = Opcion
    extra = 4


@admin.register(Pregunta)
class PreguntaAdmin(admin.ModelAdmin):
    list_display = ('enunciado_corto', 'materia', 'tipo', 'puntaje', 'activa')
    list_filter = ('materia', 'tipo', 'activa')
    search_fields = ('enunciado',)
    inlines = [OpcionInline]

    def enunciado_corto(self, obj):
        return obj.enunciado[:70]
    enunciado_corto.short_description = 'Enunciado'


class ExamenPreguntaInline(admin.TabularInline):
    model = ExamenPregunta
    extra = 0
    readonly_fields = ('orden_pregunta', 'pregunta', 'letra_correcta')


@admin.register(Examen)
class ExamenAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'materia', 'fecha_aplicacion', 'fecha_creacion')
    list_filter = ('materia',)
    inlines = [ExamenPreguntaInline]
