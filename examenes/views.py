import json
import random
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from xhtml2pdf import pisa

from .context_processors import obtener_materia_unica
from .models import Examen, ExamenPregunta, Opcion, Pregunta


def _obtener_materia_unica():
    return obtener_materia_unica()


def _parse_puntaje(raw_value):
    try:
        val = Decimal(str(raw_value or '1.0').strip())
        return val if val > 0 else Decimal('1.00')
    except (InvalidOperation, ValueError):
        return Decimal('1.00')


def registro_docente(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    errores = []
    valores = {'nombre_mostrar': '', 'username': ''}

    if request.method == 'POST':
        nombre_mostrar = request.POST.get('nombre_mostrar', '').strip()
        username = request.POST.get('username', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')
        valores = {'nombre_mostrar': nombre_mostrar, 'username': username}

        if not nombre_mostrar:
            errores.append('Ingresa el nombre con el que quieres aparecer en la plataforma.')
        if not username:
            errores.append('Ingresa un nombre de usuario para iniciar sesión.')
        elif ' ' in username:
            errores.append('El usuario no debe contener espacios.')
        elif User.objects.filter(username__iexact=username).exists():
            errores.append('Ese usuario ya está registrado. Elige otro.')

        if not password1:
            errores.append('Ingresa una contraseña.')
        elif password1 != password2:
            errores.append('Las contraseñas no coinciden.')
        else:
            usuario_temp = User(username=username, first_name=nombre_mostrar)
            try:
                validate_password(password1, user=usuario_temp)
            except ValidationError as exc:
                errores.extend(exc.messages)

        if not errores:
            user = User.objects.create_user(
                username=username,
                password=password1,
                first_name=nombre_mostrar,
            )
            login(request, user)
            messages.success(request, f'Cuenta creada correctamente. Bienvenido, {nombre_mostrar}.')
            return redirect('dashboard')

    return render(request, 'examenes/registro.html', {
        'errores': errores,
        'valores': valores,
    })


@login_required
def mi_perfil(request):
    if request.method == 'POST':
        nombre_mostrar = request.POST.get('nombre_mostrar', '').strip()
        if not nombre_mostrar:
            messages.error(request, 'El nombre a mostrar no puede quedar vacío.')
        else:
            request.user.first_name = nombre_mostrar
            request.user.last_name = ''
            request.user.save(update_fields=['first_name', 'last_name'])
            messages.success(request, 'Nombre actualizado correctamente.')
        return redirect('mi_perfil')

    return render(request, 'examenes/perfil.html', {
        'nombre_actual': request.user.get_full_name() or request.user.first_name or '',
    })


@login_required
def dashboard(request):
    materia = _obtener_materia_unica()
    preguntas_activas = Pregunta.objects.filter(materia=materia, activa=True)
    total_preguntas = preguntas_activas.count()
    total_om = preguntas_activas.filter(tipo='OM').count()
    total_vf = preguntas_activas.filter(tipo='VF').count()

    porcentaje_om = int((total_om / total_preguntas) * 100) if total_preguntas else 0
    porcentaje_vf = int((total_vf / total_preguntas) * 100) if total_preguntas else 0

    ultimos_examenes = (
        Examen.objects.filter(materia=materia)
        .annotate(num_reactivos=Count('reactivos'))
        .order_by('-fecha_creacion')[:5]
    )

    context = {
        'materia': materia,
        'total_preguntas': total_preguntas,
        'total_examenes': Examen.objects.filter(materia=materia).count(),
        'total_om': total_om,
        'total_vf': total_vf,
        'porcentaje_om': porcentaje_om,
        'porcentaje_vf': porcentaje_vf,
        'ultimos_examenes': ultimos_examenes,
    }
    return render(request, 'examenes/dashboard.html', context)


@login_required
def configurar_materia(request):
    materia = _obtener_materia_unica()
    if request.method == 'POST':
        clave = request.POST.get('clave', '').strip()
        nombre = request.POST.get('nombre', '').strip()
        descripcion = request.POST.get('descripcion', '').strip()
        if clave and nombre:
            materia.clave = clave
            materia.nombre = nombre
            materia.descripcion = descripcion
            materia.save()
            messages.success(request, 'Datos de la materia actualizados correctamente.')
        return redirect('configurar_materia')

    return render(request, 'examenes/configurar_materia.html', {
        'materia': materia,
    })


@login_required
def banco_preguntas(request):
    materia = _obtener_materia_unica()
    tipo = request.GET.get('tipo', '').strip()
    busqueda = request.GET.get('q', '').strip()

    preguntas_qs = (
        Pregunta.objects.prefetch_related('opciones')
        .filter(materia=materia, activa=True)
        .order_by('-id')
    )

    if tipo in ('OM', 'VF'):
        preguntas_qs = preguntas_qs.filter(tipo=tipo)
    if busqueda:
        digits = ''.join(ch for ch in busqueda if ch.isdigit())
        q_filter = Q(enunciado__icontains=busqueda)
        if digits:
            q_filter |= Q(id=int(digits))
        preguntas_qs = preguntas_qs.filter(q_filter)

    total_filtradas = preguntas_qs.count()
    paginator = Paginator(preguntas_qs, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'examenes/banco_preguntas.html', {
        'materia': materia,
        'preguntas': page_obj,
        'page_obj': page_obj,
        'total_filtradas': total_filtradas,
        'filtros': {
            'tipo': tipo,
            'q': busqueda,
        },
    })


@login_required
def crear_pregunta(request):
    materia = _obtener_materia_unica()

    if request.method == 'POST':
        tipo = request.POST.get('tipo', 'OM')
        enunciado = request.POST.get('enunciado', '').strip()
        puntaje = _parse_puntaje(request.POST.get('puntaje'))

        if not enunciado:
            messages.error(request, 'El enunciado de la pregunta es obligatorio.')
            return redirect('crear_pregunta')

        pregunta = Pregunta.objects.create(
            materia=materia,
            tipo=tipo if tipo in ('OM', 'VF') else 'OM',
            enunciado=enunciado,
            puntaje=puntaje,
        )

        if pregunta.tipo == 'OM':
            correcta_idx = request.POST.get('opcion_correcta_om', '1')
            for i in range(1, 5):
                texto = request.POST.get(f'opcion_{i}', '').strip()
                if texto:
                    Opcion.objects.create(
                        pregunta=pregunta,
                        texto_opcion=texto,
                        es_correcta=(str(i) == correcta_idx),
                    )
        else:
            correcta_vf = request.POST.get('opcion_correcta_vf', 'V')
            Opcion.objects.create(pregunta=pregunta, texto_opcion='Verdadero', es_correcta=(correcta_vf == 'V'))
            Opcion.objects.create(pregunta=pregunta, texto_opcion='Falso', es_correcta=(correcta_vf == 'F'))

        messages.success(request, 'Pregunta agregada al banco correctamente.')
        return redirect('banco_preguntas')

    opciones_iniciales = [
        {'idx': 1, 'letra': 'A', 'texto': '', 'es_correcta': True},
        {'idx': 2, 'letra': 'B', 'texto': '', 'es_correcta': False},
        {'idx': 3, 'letra': 'C', 'texto': '', 'es_correcta': False},
        {'idx': 4, 'letra': 'D', 'texto': '', 'es_correcta': False},
    ]

    return render(request, 'examenes/crear_pregunta.html', {
        'materia': materia,
        'modo_edicion': False,
        'pregunta': None,
        'opciones_om': opciones_iniciales,
        'vf_correcta': 'V',
    })


@login_required
def editar_pregunta(request, pregunta_id):
    materia = _obtener_materia_unica()
    pregunta = get_object_or_404(
        Pregunta.objects.prefetch_related('opciones'),
        id=pregunta_id,
        materia=materia,
        activa=True,
    )

    if request.method == 'POST':
        nuevo_tipo = request.POST.get('tipo', pregunta.tipo)
        if nuevo_tipo not in ('OM', 'VF'):
            nuevo_tipo = pregunta.tipo
        enunciado = request.POST.get('enunciado', '').strip()
        puntaje = _parse_puntaje(request.POST.get('puntaje'))

        if not enunciado:
            messages.error(request, 'El enunciado de la pregunta es obligatorio.')
            return redirect('editar_pregunta', pregunta_id=pregunta.id)

        tipo_anterior = pregunta.tipo
        pregunta.tipo = nuevo_tipo
        pregunta.enunciado = enunciado
        pregunta.puntaje = puntaje
        pregunta.save()

        opciones_actuales = list(pregunta.opciones.order_by('id'))

        if nuevo_tipo == 'OM':
            correcta_idx = request.POST.get('opcion_correcta_om', '1')
            nuevos_datos = []
            for i in range(1, 5):
                texto = request.POST.get(f'opcion_{i}', '').strip()
                if texto:
                    nuevos_datos.append((texto, str(i) == correcta_idx))

            if tipo_anterior == 'OM' and len(opciones_actuales) == len(nuevos_datos):
                for op, (texto, correcta) in zip(opciones_actuales, nuevos_datos):
                    op.texto_opcion = texto
                    op.es_correcta = correcta
                    op.save()
            else:
                pregunta.opciones.all().delete()
                for texto, correcta in nuevos_datos:
                    Opcion.objects.create(pregunta=pregunta, texto_opcion=texto, es_correcta=correcta)
        else:
            correcta_vf = request.POST.get('opcion_correcta_vf', 'V')
            if tipo_anterior == 'VF' and len(opciones_actuales) == 2:
                opciones_actuales.sort(key=lambda o: 0 if 'verdadero' in o.texto_opcion.lower() else 1)
                opciones_actuales[0].texto_opcion = 'Verdadero'
                opciones_actuales[0].es_correcta = (correcta_vf == 'V')
                opciones_actuales[0].save()
                opciones_actuales[1].texto_opcion = 'Falso'
                opciones_actuales[1].es_correcta = (correcta_vf == 'F')
                opciones_actuales[1].save()
            else:
                pregunta.opciones.all().delete()
                Opcion.objects.create(pregunta=pregunta, texto_opcion='Verdadero', es_correcta=(correcta_vf == 'V'))
                Opcion.objects.create(pregunta=pregunta, texto_opcion='Falso', es_correcta=(correcta_vf == 'F'))

        messages.success(request, 'Cambios guardados en el banco de preguntas.')
        return redirect('banco_preguntas')

    opciones_db = list(pregunta.opciones.order_by('id'))
    letras = ['A', 'B', 'C', 'D']
    opciones_om = []
    if pregunta.tipo == 'OM':
        for idx in range(4):
            if idx < len(opciones_db):
                op = opciones_db[idx]
                opciones_om.append({
                    'idx': idx + 1,
                    'letra': letras[idx],
                    'texto': op.texto_opcion,
                    'es_correcta': op.es_correcta,
                })
            else:
                opciones_om.append({
                    'idx': idx + 1,
                    'letra': letras[idx],
                    'texto': '',
                    'es_correcta': False,
                })
        if not any(o['es_correcta'] for o in opciones_om):
            opciones_om[0]['es_correcta'] = True
        vf_correcta = 'V'
    else:
        for idx in range(4):
            opciones_om.append({
                'idx': idx + 1,
                'letra': letras[idx],
                'texto': '',
                'es_correcta': idx == 0,
            })
        vf_correcta = 'V'
        for op in opciones_db:
            if op.es_correcta and 'falso' in op.texto_opcion.lower():
                vf_correcta = 'F'

    return render(request, 'examenes/crear_pregunta.html', {
        'materia': materia,
        'modo_edicion': True,
        'pregunta': pregunta,
        'opciones_om': opciones_om,
        'vf_correcta': vf_correcta,
    })


@login_required
def eliminar_pregunta(request, pregunta_id):
    if request.method == 'POST':
        pregunta = get_object_or_404(Pregunta, id=pregunta_id)
        pregunta.activa = False
        pregunta.save()
        messages.info(request, 'Reactivo retirado del banco activo.')
    return redirect('banco_preguntas')


@login_required
def mis_examenes(request):
    materia = _obtener_materia_unica()
    busqueda = request.GET.get('q', '').strip()
    examenes_qs = (
        Examen.objects.filter(materia=materia)
        .annotate(num_reactivos=Count('reactivos'))
        .order_by('-fecha_creacion')
    )
    if busqueda:
        examenes_qs = examenes_qs.filter(titulo__icontains=busqueda)

    total_examenes = examenes_qs.count()
    paginator = Paginator(examenes_qs, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'examenes/mis_examenes.html', {
        'materia': materia,
        'examenes': page_obj,
        'page_obj': page_obj,
        'total_examenes': total_examenes,
        'q': busqueda,
    })


@login_required
def eliminar_examen(request, examen_id):
    if request.method == 'POST':
        examen = get_object_or_404(Examen, id=examen_id)
        titulo = examen.titulo
        examen.delete()
        messages.info(request, f'Examen "{titulo}" eliminado.')
    return redirect('mis_examenes')


@login_required
def crear_examen(request):
    materia = _obtener_materia_unica()
    preguntas_disponibles = (
        Pregunta.objects.prefetch_related('opciones')
        .filter(materia=materia, activa=True)
        .order_by('-id')
    )

    if request.method == 'POST':
        titulo = request.POST.get('titulo', '').strip()
        fecha_aplicacion = request.POST.get('fecha_aplicacion') or None
        instrucciones = request.POST.get('instrucciones', '').strip()
        modo = request.POST.get('modo', 'aleatorio')
        mezclar_preguntas = request.POST.get('mezclar_preguntas') == 'on'
        mezclar_incisos = request.POST.get('mezclar_incisos') == 'on'

        if not titulo:
            messages.error(request, 'Ingresa un título para el examen.')
            return redirect('crear_examen')

        if modo == 'manual':
            orden_raw = request.POST.get('preguntas_orden', '').strip()
            if orden_raw:
                ids_ordenados = [x.strip() for x in orden_raw.split(',') if x.strip().isdigit()]
            else:
                ids_ordenados = [x for x in request.POST.getlist('preguntas_ids') if str(x).isdigit()]

            preguntas_map = {
                p.id: p for p in Pregunta.objects.prefetch_related('opciones').filter(
                    id__in=ids_ordenados, materia=materia, activa=True
                )
            }
            seleccionadas = []
            vistos = set()
            for pid_str in ids_ordenados:
                pid = int(pid_str)
                if pid in preguntas_map and pid not in vistos:
                    seleccionadas.append(preguntas_map[pid])
                    vistos.add(pid)
        else:
            try:
                cantidad = max(1, int(request.POST.get('cantidad_aleatoria', 10)))
            except ValueError:
                cantidad = 10
            pool_list = list(
                Pregunta.objects.prefetch_related('opciones').filter(
                    materia=materia, activa=True
                )
            )
            cantidad = min(cantidad, len(pool_list))
            seleccionadas = random.sample(pool_list, cantidad) if cantidad > 0 else []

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

    modo_inicial = request.GET.get('modo', '')
    if modo_inicial not in ('aleatorio', 'manual'):
        modo_inicial = ''

    return render(request, 'examenes/crear_examen.html', {
        'materia': materia,
        'preguntas': preguntas_disponibles,
        'total_disponibles': preguntas_disponibles.count(),
        'modo_inicial': modo_inicial,
    })


def _construir_reactivos_ordenados(examen):
    reactivos_render = []
    letras_om = ['A', 'B', 'C', 'D', 'E']

    for ep in examen.reactivos.select_related('pregunta').prefetch_related('pregunta__opciones').all():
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
            'ep_id': ep.id,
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
    total_puntaje = sum((r['puntaje'] for r in reactivos), Decimal('0'))
    return render(request, 'examenes/detalle_examen.html', {
        'examen': examen,
        'reactivos': reactivos,
        'total_puntaje': total_puntaje,
    })


@login_required
def reordenar_examen(request, examen_id):
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Método no permitido'}, status=405)

    examen = get_object_or_404(Examen, id=examen_id)
    try:
        payload = json.loads(request.body.decode('utf-8'))
        orden_ids = [int(x) for x in payload.get('orden', [])]
    except (ValueError, TypeError, json.JSONDecodeError):
        return JsonResponse({'ok': False, 'error': 'Datos inválidos'}, status=400)

    reactivos_map = {ep.id: ep for ep in examen.reactivos.all()}
    if not orden_ids or set(orden_ids) != set(reactivos_map.keys()) or len(orden_ids) != len(reactivos_map):
        return JsonResponse({'ok': False, 'error': 'Lista de reactivos incompleta'}, status=400)

    actualizados = []
    for idx, ep_id in enumerate(orden_ids, start=1):
        ep = reactivos_map[ep_id]
        ep.orden_pregunta = idx
        actualizados.append(ep)

    with transaction.atomic():
        ExamenPregunta.objects.bulk_update(actualizados, ['orden_pregunta'])

    return JsonResponse({'ok': True})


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
    profesor = request.user.get_full_name() or request.user.username
    return _render_pdf(
        'examenes/pdf_examen.html',
        {'examen': examen, 'reactivos': reactivos, 'profesor': profesor},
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
