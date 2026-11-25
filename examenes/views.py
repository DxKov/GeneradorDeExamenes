import random
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.template.loader import render_to_string
from xhtml2pdf import pisa

from .models import Materia, Tema, Pregunta, Opcion, Examen, ExamenPregunta


def _obtener_materia_unica():
    materia = Materia.objects.first()
    if not materia:
        materia = Materia.objects.create(
            clave='CC-101',
            nombre='Fundamentos de Ciencias de la Computación',
            descripcion='Banco principal de reactivos de la asignatura.'
        )
    return materia


@login_required
def dashboard(request):
    materia = _obtener_materia_unica()
    context = {
        'materia': materia,
        'total_temas': materia.temas.count(),
        'total_preguntas': Pregunta.objects.filter(tema__materia=materia, activa=True).count(),
        'total_examenes': Examen.objects.filter(materia=materia).count(),
        'ultimos_examenes': Examen.objects.filter(materia=materia).order_by('-fecha_creacion')[:5],
    }
    return render(request, 'examenes/dashboard.html', context)


@login_required
def configurar_materia(request):
    materia = _obtener_materia_unica()
    if request.method == 'POST':
        accion = request.POST.get('accion')
        if accion == 'editar_materia':
            materia.clave = request.POST.get('clave').strip()
            materia.nombre = request.POST.get('nombre').strip()
            materia.descripcion = request.POST.get('descripcion', '').strip()
            materia.save()
            messages.success(request, 'Datos de la materia actualizados correctamente.')
        elif accion == 'nuevo_tema':
            nombre_tema = request.POST.get('nombre_tema', '').strip()
            if nombre_tema:
                Tema.objects.create(materia=materia, nombre=nombre_tema)
                messages.success(request, f'Tema "{nombre_tema}" agregado.')
        return redirect('configurar_materia')

    return render(request, 'examenes/configurar_materia.html', {
        'materia': materia,
        'temas': materia.temas.all(),
    })


@login_required
def banco_preguntas(request):
    materia = _obtener_materia_unica()
    tema_id = request.GET.get('tema')
    tipo = request.GET.get('tipo')
    dificultad = request.GET.get('dificultad')
    busqueda = request.GET.get('q', '').strip()

    preguntas = Pregunta.objects.select_related('tema').prefetch_related('opciones').filter(
        tema__materia=materia, activa=True
    ).order_by('tema__nombre', 'id')

    if tema_id:
        preguntas = preguntas.filter(tema_id=tema_id)
    if tipo:
        preguntas = preguntas.filter(tipo=tipo)
    if dificultad:
        preguntas = preguntas.filter(dificultad=dificultad)
    if busqueda:
        preguntas = preguntas.filter(enunciado__icontains=busqueda)

    return render(request, 'examenes/banco_preguntas.html', {
        'materia': materia,
        'preguntas': preguntas,
        'temas': materia.temas.all(),
        'filtros': request.GET,
    })


@login_required
def crear_pregunta(request):
    materia = _obtener_materia_unica()
    temas = materia.temas.all()
    if not temas.exists():
        Tema.objects.create(materia=materia, nombre='Unidad 1 - General')
        temas = materia.temas.all()

    if request.method == 'POST':
        tema_id = request.POST.get('tema')
        tipo = request.POST.get('tipo')
        dificultad = request.POST.get('dificultad')
        enunciado = request.POST.get('enunciado', '').strip()
        puntaje = request.POST.get('puntaje') or 1.0

        tema = get_object_or_404(Tema, id=tema_id)
        pregunta = Pregunta.objects.create(
            tema=tema,
            tipo=tipo,
            dificultad=dificultad,
            enunciado=enunciado,
            puntaje=puntaje,
        )

        if tipo == 'OM':
            correcta_idx = request.POST.get('opcion_correcta_om', '1')
            for i in range(1, 5):
                texto = request.POST.get(f'opcion_{i}', '').strip()
                if texto:
                    Opcion.objects.create(
                        pregunta=pregunta,
                        texto_opcion=texto,
                        es_correcta=(str(i) == correcta_idx)
                    )
        else:  # Verdadero / Falso
            correcta_vf = request.POST.get('opcion_correcta_vf', 'V')
            Opcion.objects.create(pregunta=pregunta, texto_opcion='Verdadero', es_correcta=(correcta_vf == 'V'))
            Opcion.objects.create(pregunta=pregunta, texto_opcion='Falso', es_correcta=(correcta_vf == 'F'))

        messages.success(request, 'Pregunta agregada al banco correctamente.')
        return redirect('banco_preguntas')

    return render(request, 'examenes/crear_pregunta.html', {'materia': materia, 'temas': temas})


@login_required
def eliminar_pregunta(request, pregunta_id):
    if request.method == 'POST':
        pregunta = get_object_or_404(Pregunta, id=pregunta_id)
        pregunta.activa = False
        pregunta.save()
        messages.info(request, 'Reactivo retirado del banco activo.')
    return redirect('banco_preguntas')


@login_required
def crear_examen(request):
    materia = _obtener_materia_unica()
    temas = materia.temas.all()
    preguntas_disponibles = Pregunta.objects.select_related('tema').prefetch_related('opciones').filter(
        tema__materia=materia, activa=True
    ).order_by('tema__nombre', 'id')

    if request.method == 'POST':
        titulo = request.POST.get('titulo')
        fecha_aplicacion = request.POST.get('fecha_aplicacion') or None
        instrucciones = request.POST.get('instrucciones')
        modo = request.POST.get('modo')
        mezclar_preguntas = request.POST.get('mezclar_preguntas') == 'on'
        mezclar_incisos = request.POST.get('mezclar_incisos') == 'on'

        if modo == 'manual':
            ids_seleccionados = request.POST.getlist('preguntas_ids')
            seleccionadas = list(Pregunta.objects.filter(id__in=ids_seleccionados, activa=True))
        else:
            tema_filtro = request.POST.get('tema_aleatorio')
            cantidad = int(request.POST.get('cantidad_aleatoria', 10))
            pool = Pregunta.objects.filter(tema__materia=materia, activa=True)
            if tema_filtro:
                pool = pool.filter(tema_id=tema_filtro)
            pool_list = list(pool)
            cantidad = min(cantidad, len(pool_list))
            seleccionadas = random.sample(pool_list, cantidad)

        if not seleccionadas:
            messages.error(request, 'Selecciona al menos una pregunta para generar el examen.')
            return redirect('crear_examen')

        if mezclar_preguntas:
            random.shuffle(seleccionadas)

        examen = Examen.objects.create(
            materia=materia,
            titulo=titulo,
            fecha_aplicacion=fecha_aplicacion,
            instrucciones=instrucciones,
        )

        letras_om = ['A', 'B', 'C', 'D', 'E']

        for idx, pregunta in enumerate(seleccionadas, start=1):
            opciones = list(pregunta.opciones.all())
            letra_correcta = '?'

            if pregunta.tipo == 'OM':
                if mezclar_incisos:
                    random.shuffle(opciones)
                orden_ids = [op.id for op in opciones]
                for i, op in enumerate(opciones):
                    if op.es_correcta and i < len(letras_om):
                        letra_correcta = letras_om[i]
                        break
            else:
                opciones.sort(key=lambda o: 0 if 'verdadero' in o.texto_opcion.lower() else 1)
                orden_ids = [op.id for op in opciones]
                for op in opciones:
                    if op.es_correcta:
                        letra_correcta = 'V' if 'verdadero' in op.texto_opcion.lower() else 'F'
                        break

            ExamenPregunta.objects.create(
                examen=examen,
                pregunta=pregunta,
                orden_pregunta=idx,
                orden_opciones_json=orden_ids,
                letra_correcta=letra_correcta,
            )

        messages.success(request, f'Examen "{examen.titulo}" generado con {len(seleccionadas)} reactivos.')
        return redirect('detalle_examen', examen_id=examen.id)

    return render(request, 'examenes/crear_examen.html', {
        'materia': materia,
        'temas': temas,
        'preguntas': preguntas_disponibles,
    })


def _construir_reactivos_ordenados(examen):
    reactivos_render = []
    letras_om = ['A', 'B', 'C', 'D', 'E']

    for ep in examen.reactivos.select_related('pregunta').all():
        opciones_dict = {op.id: op for op in ep.pregunta.opciones.all()}
        opciones_ordenadas = []
        for i, op_id in enumerate(ep.orden_opciones_json):
            op = opciones_dict.get(op_id)
            if op:
                etiqueta = letras_om[i] if ep.pregunta.tipo == 'OM' else ('V' if 'verdadero' in op.texto_opcion.lower() else 'F')
                opciones_ordenadas.append({
                    'etiqueta': etiqueta,
                    'texto': op.texto_opcion,
                    'es_correcta': op.es_correcta,
                })
        reactivos_render.append({
            'numero': ep.orden_pregunta,
            'enunciado': ep.pregunta.enunciado,
            'tipo': ep.pregunta.tipo,
            'puntaje': ep.pregunta.puntaje,
            'opciones': opciones_ordenadas,
            'letra_correcta': ep.letra_correcta,
        })
    return reactivos_render


@login_required
def detalle_examen(request, examen_id):
    examen = get_object_or_404(Examen, id=examen_id)
    reactivos = _construir_reactivos_ordenados(examen)
    return render(request, 'examenes/detalle_examen.html', {'examen': examen, 'reactivos': reactivos})


def _render_pdf(template_src, context_dict, filename):
    html_string = render_to_string(template_src, context_dict)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="{filename}"'
    pisa_status = pisa.CreatePDF(html_string, dest=response)
    if pisa_status.err:
        return HttpResponse('Error al generar el documento PDF', status=500)
    return response


@login_required
def generar_pdf_examen(request, examen_id):
    examen = get_object_or_404(Examen, id=examen_id)
    reactivos = _construir_reactivos_ordenados(examen)
    return _render_pdf(
        'examenes/pdf_examen.html',
        {'examen': examen, 'reactivos': reactivos},
        f'Examen_{examen.id}_{examen.materia.clave}.pdf',
    )


@login_required
def generar_pdf_clave(request, examen_id):
    examen = get_object_or_404(Examen, id=examen_id)
    reactivos = _construir_reactivos_ordenados(examen)
    return _render_pdf(
        'examenes/pdf_clave.html',
        {'examen': examen, 'reactivos': reactivos},
        f'Clave_Respuestas_{examen.id}_{examen.materia.clave}.pdf',
    )