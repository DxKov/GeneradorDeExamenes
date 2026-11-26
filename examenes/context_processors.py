from .models import Materia


def obtener_materia_unica():
    materia = Materia.objects.first()
    if not materia:
        materia = Materia.objects.create(
            clave='CC-101',
            nombre='Fundamentos de Ciencias de la Computación',
            descripcion='Banco principal de reactivos de la asignatura.'
        )
    return materia


def materia_actual(request):
    if getattr(request, 'user', None) and request.user.is_authenticated:
        return {'materia_sidebar': obtener_materia_unica()}
    return {'materia_sidebar': None}
