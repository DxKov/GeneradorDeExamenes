from django.contrib import admin
from .models import Materia, Tema, Pregunta, Opcion, Examen, ExamenPregunta


class TemaInline(admin.TabularInline):
    model = Tema
    extra = 1


@admin.register(Materia)
class MateriaAdmin(admin.ModelAdmin):
    list_display = ('clave', 'nombre')
    search_fields = ('clave', 'nombre')
    inlines = [TemaInline]


@admin.register(Tema)
class TemaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'materia')
    list_filter = ('materia',)
    search_fields = ('nombre',)


class OpcionInline(admin.TabularInline):
    model = Opcion
    extra = 4


@admin.register(Pregunta)
class PreguntaAdmin(admin.ModelAdmin):
    list_display = ('enunciado_corto', 'tema', 'tipo', 'dificultad', 'puntaje', 'activa')
    list_filter = ('tema__materia', 'tema', 'tipo', 'dificultad', 'activa')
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