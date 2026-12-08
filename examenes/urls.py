from django.urls import path
from . import views

urlpatterns = [
    path('registro/', views.registro_docente, name='registro'),
    path('perfil/', views.mi_perfil, name='mi_perfil'),
    path('', views.dashboard, name='dashboard'),
    path('configurar-materia/', views.configurar_materia, name='configurar_materia'),
    path('banco/', views.banco_preguntas, name='banco_preguntas'),
    path('banco/nueva-pregunta/', views.crear_pregunta, name='crear_pregunta'),
    path('banco/editar-pregunta/<int:pregunta_id>/', views.editar_pregunta, name='editar_pregunta'),
    path('banco/eliminar-pregunta/<int:pregunta_id>/', views.eliminar_pregunta, name='eliminar_pregunta'),
    path('examenes/', views.mis_examenes, name='mis_examenes'),
    path('examen/crear/', views.crear_examen, name='crear_examen'),
    path('examen/<int:examen_id>/', views.detalle_examen, name='detalle_examen'),
    path('examen/<int:examen_id>/reordenar/', views.reordenar_examen, name='reordenar_examen'),
    path('examen/<int:examen_id>/eliminar/', views.eliminar_examen, name='eliminar_examen'),
    path('examen/<int:examen_id>/pdf/', views.generar_pdf_examen, name='generar_pdf_examen'),
    path('examen/<int:examen_id>/clave-pdf/', views.generar_pdf_clave, name='generar_pdf_clave'),
]
