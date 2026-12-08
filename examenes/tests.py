from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Examen, ExamenPregunta, Materia, Opcion, Pregunta


class GeneradorExamenesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='docente',
            password='password123',
            first_name='Andrea',
            last_name='Martínez',
        )
        self.materia = Materia.objects.create(
            clave='CC-204',
            nombre='Estructuras de Datos',
            descripcion='Asignatura principal',
        )

        self.pregunta_om = Pregunta.objects.create(
            materia=self.materia,
            tipo='OM',
            enunciado='¿Complejidad de acceso por índice en un arreglo?',
            puntaje=2.0,
        )
        Opcion.objects.create(pregunta=self.pregunta_om, texto_opcion='O(1)', es_correcta=True)
        Opcion.objects.create(pregunta=self.pregunta_om, texto_opcion='O(n)', es_correcta=False)
        Opcion.objects.create(pregunta=self.pregunta_om, texto_opcion='O(log n)', es_correcta=False)
        Opcion.objects.create(pregunta=self.pregunta_om, texto_opcion='O(n^2)', es_correcta=False)

        self.pregunta_vf = Pregunta.objects.create(
            materia=self.materia,
            tipo='VF',
            enunciado='Una pila sigue el principio LIFO.',
            puntaje=1.0,
        )
        Opcion.objects.create(pregunta=self.pregunta_vf, texto_opcion='Verdadero', es_correcta=True)
        Opcion.objects.create(pregunta=self.pregunta_vf, texto_opcion='Falso', es_correcta=False)

    def test_login_y_dashboard(self):
        resp_login = self.client.get(reverse('login'))
        self.assertEqual(resp_login.status_code, 200)
        self.assertContains(resp_login, 'Inicia sesión')

        self.client.login(username='docente', password='password123')
        resp_dash = self.client.get(reverse('dashboard'))
        self.assertEqual(resp_dash.status_code, 200)
        self.assertContains(resp_dash, 'Reactivos en el banco')
        self.assertContains(resp_dash, 'Estructuras de Datos')
        self.assertNotContains(resp_dash, 'Unidades temáticas')

    def test_banco_crear_editar_y_eliminar_pregunta(self):
        self.client.login(username='docente', password='password123')

        resp_banco = self.client.get(reverse('banco_preguntas'), {'tipo': 'OM', 'q': 'arreglo'})
        self.assertEqual(resp_banco.status_code, 200)
        self.assertContains(resp_banco, 'Complejidad de acceso')
        self.assertNotContains(resp_banco, 'Unidad')

        resp_crear = self.client.post(reverse('crear_pregunta'), {
            'tipo': 'OM',
            'puntaje': '1.5',
            'enunciado': '¿Qué estructura usa FIFO?',
            'opcion_correcta_om': '2',
            'opcion_1': 'Pila',
            'opcion_2': 'Cola',
            'opcion_3': 'Árbol',
            'opcion_4': 'Grafo',
        })
        self.assertRedirects(resp_crear, reverse('banco_preguntas'))
        nueva = Pregunta.objects.get(enunciado='¿Qué estructura usa FIFO?')
        self.assertEqual(nueva.opciones.filter(es_correcta=True).first().texto_opcion, 'Cola')

        resp_edit_get = self.client.get(reverse('editar_pregunta', args=[nueva.id]))
        self.assertEqual(resp_edit_get.status_code, 200)
        self.assertContains(resp_edit_get, 'Editar pregunta')

        resp_edit_post = self.client.post(reverse('editar_pregunta', args=[nueva.id]), {
            'tipo': 'OM',
            'puntaje': '2.0',
            'enunciado': '¿Qué estructura lineal usa FIFO?',
            'opcion_correcta_om': '1',
            'opcion_1': 'Cola (Queue)',
            'opcion_2': 'Pila',
            'opcion_3': 'Árbol',
            'opcion_4': 'Grafo',
        })
        self.assertRedirects(resp_edit_post, reverse('banco_preguntas'))
        nueva.refresh_from_db()
        self.assertEqual(nueva.enunciado, '¿Qué estructura lineal usa FIFO?')
        self.assertEqual(nueva.opciones.filter(es_correcta=True).first().texto_opcion, 'Cola (Queue)')

        resp_del = self.client.post(reverse('eliminar_pregunta', args=[nueva.id]))
        self.assertRedirects(resp_del, reverse('banco_preguntas'))
        nueva.refresh_from_db()
        self.assertFalse(nueva.activa)

    def test_generar_examen_manual_aleatorio_y_pdfs(self):
        self.client.login(username='docente', password='password123')

        resp_form = self.client.get(reverse('crear_examen'))
        self.assertEqual(resp_form.status_code, 200)
        self.assertContains(resp_form, 'Generar examen')
        self.assertContains(resp_form, 'PRUEBA')

        resp_manual = self.client.post(reverse('crear_examen'), {
            'titulo': 'Parcial 1',
            'fecha_aplicacion': '2026-11-30',
            'instrucciones': 'Responde con claridad.',
            'modo': 'manual',
            'preguntas_ids': [self.pregunta_om.id, self.pregunta_vf.id],
            'preguntas_orden': f'{self.pregunta_vf.id},{self.pregunta_om.id}',
            'mezclar_incisos': 'on',
        })
        examen = Examen.objects.get(titulo='Parcial 1')
        self.assertRedirects(resp_manual, reverse('detalle_examen', args=[examen.id]))
        reactivos_ex = list(ExamenPregunta.objects.filter(examen=examen))
        self.assertEqual(len(reactivos_ex), 2)
        self.assertEqual(reactivos_ex[0].pregunta_id, self.pregunta_vf.id)
        self.assertEqual(reactivos_ex[1].pregunta_id, self.pregunta_om.id)

        resp_reord = self.client.post(
            reverse('reordenar_examen', args=[examen.id]),
            data='{"orden": [' + str(reactivos_ex[1].id) + ',' + str(reactivos_ex[0].id) + ']}',
            content_type='application/json',
        )
        self.assertEqual(resp_reord.status_code, 200)
        reactivos_reord = list(ExamenPregunta.objects.filter(examen=examen))
        self.assertEqual(reactivos_reord[0].pregunta_id, self.pregunta_om.id)
        self.assertEqual(reactivos_reord[1].pregunta_id, self.pregunta_vf.id)

        resp_det = self.client.get(reverse('detalle_examen', args=[examen.id]))
        self.assertEqual(resp_det.status_code, 200)
        self.assertContains(resp_det, 'Parcial 1')

        resp_pdf = self.client.get(reverse('generar_pdf_examen', args=[examen.id]))
        self.assertEqual(resp_pdf.status_code, 200)
        self.assertEqual(resp_pdf['Content-Type'], 'application/pdf')

        resp_clave = self.client.get(reverse('generar_pdf_clave', args=[examen.id]))
        self.assertEqual(resp_clave.status_code, 200)
        self.assertEqual(resp_clave['Content-Type'], 'application/pdf')

        resp_lista = self.client.get(reverse('mis_examenes'))
        self.assertEqual(resp_lista.status_code, 200)
        self.assertContains(resp_lista, 'Parcial 1')

        resp_aleatorio = self.client.post(reverse('crear_examen'), {
            'titulo': 'Examen Aleatorio',
            'modo': 'aleatorio',
            'cantidad_aleatoria': '2',
            'mezclar_preguntas': 'on',
            'mezclar_incisos': 'on',
        })
        examen_rand = Examen.objects.get(titulo='Examen Aleatorio')
        self.assertRedirects(resp_aleatorio, reverse('detalle_examen', args=[examen_rand.id]))
        self.assertEqual(examen_rand.reactivos.count(), 2)

        resp_del_ex = self.client.post(reverse('eliminar_examen', args=[examen_rand.id]))
        self.assertRedirects(resp_del_ex, reverse('mis_examenes'))
        self.assertFalse(Examen.objects.filter(id=examen_rand.id).exists())

    def test_configurar_materia(self):
        self.client.login(username='docente', password='password123')
        resp_get = self.client.get(reverse('configurar_materia'))
        self.assertEqual(resp_get.status_code, 200)

        self.client.post(reverse('configurar_materia'), {
            'clave': 'CC-300',
            'nombre': 'Algoritmos Avanzados',
            'descripcion': 'Curso actualizado',
        })
        self.materia.refresh_from_db()
        self.assertEqual(self.materia.clave, 'CC-300')
        self.assertEqual(self.materia.nombre, 'Algoritmos Avanzados')

    def test_registro_y_nombre_visible_distinto_al_usuario(self):
        resp_get = self.client.get(reverse('registro'))
        self.assertEqual(resp_get.status_code, 200)
        self.assertContains(resp_get, 'Crear cuenta')

        resp_post = self.client.post(reverse('registro'), {
            'nombre_mostrar': 'Prof. Alberto',
            'username': 'alberto_login',
            'password1': 'ClaveSegura2026!',
            'password2': 'ClaveSegura2026!',
        })
        self.assertRedirects(resp_post, reverse('dashboard'))

        resp_dash = self.client.get(reverse('dashboard'))
        self.assertContains(resp_dash, 'Hola, Prof. Alberto.')
        self.assertNotContains(resp_dash, 'Hola, alberto_login.')

        resp_perfil = self.client.post(reverse('mi_perfil'), {
            'nombre_mostrar': 'Alberto Román',
        })
        self.assertRedirects(resp_perfil, reverse('mi_perfil'))
        usuario = User.objects.get(username='alberto_login')
        self.assertEqual(usuario.first_name, 'Alberto Román')
        self.assertEqual(usuario.username, 'alberto_login')
