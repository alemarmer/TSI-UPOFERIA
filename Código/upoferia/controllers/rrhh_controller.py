# Autor: Juanjo (Personal - RRHH y Turnos)
"""Controladores web de Personal (RRHH y Turnos).

Un controlador es una clase de Python que responde a direcciones web (URL) de Odoo. Aquí hay tres rutas
de solo lectura (GET) para usuarios que han iniciado sesión (auth='user'):

    /upoferia/rrhh/empleados   JSON  empleados, con filtros (rol, activo, q) y paginación (limit, offset)
    /upoferia/rrhh/turnos      JSON  turnos de un periodo (desde, hasta) con sus empleados
    /upoferia/rrhh/cuadrante   HTML  cuadrante de una semana (semana = cualquier fecha de esa semana)

Las tres consultan con request.env, que es el entorno del usuario conectado: se le aplican sus permisos
(ir.model.access.csv) y sus reglas de registro. Si no puede leer el modelo, la respuesta es 403.
Una petición mal formada (fecha inválida, periodo demasiado largo...) responde 400 con un mensaje.
No se devuelve el DNI de nadie.
"""
from datetime import datetime, timedelta

from odoo import fields, http
from odoo.exceptions import AccessError
from odoo.http import request

MAX_DIAS_PERIODO = 93        # el mismo límite que el asistente del informe IF-19
LIMITE_POR_DEFECTO = 50
LIMITE_MAXIMO = 200
DIAS_SEMANA = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
COLOR_ESTADO = {'pendiente': 'warn', 'en_curso': 'info', 'finalizado': 'muted'}


class PeticionNoValida(Exception):
    """Un parámetro de la URL no es válido: se responde 400 con el mensaje."""


# ---------------------------------------------------------------------------
# Funciones auxiliares: leer y validar los parámetros de la URL
# (todos los parámetros llegan como texto; aquí se convierten y se comprueban)
# ---------------------------------------------------------------------------
def _fecha(texto, nombre):
    """'2026-12-07' → date. Si el parámetro no viene, devuelve None."""
    if not texto:
        return None
    try:
        return datetime.strptime(texto.strip(), '%Y-%m-%d').date()
    except ValueError:
        raise PeticionNoValida('El parámetro «%s» debe ser una fecha con formato AAAA-MM-DD.' % nombre)


def _entero(texto, nombre, por_defecto, minimo, maximo):
    """Número entero de la URL, acotado entre un mínimo y un máximo."""
    if texto in (None, ''):
        return por_defecto
    try:
        numero = int(texto)
    except ValueError:
        raise PeticionNoValida('El parámetro «%s» debe ser un número entero.' % nombre)
    return max(minimo, min(maximo, numero))


def _booleano(texto, nombre):
    """'1', 'true', 'si'... → True · '0', 'false', 'no' → False · otra cosa → 400."""
    valor = texto.strip().lower()
    if valor in ('1', 'true', 'si', 'sí', 'yes'):
        return True
    if valor in ('0', 'false', 'no'):
        return False
    raise PeticionNoValida('El parámetro «%s» debe ser 1/0, true/false o si/no.' % nombre)


def _hora(valor):
    """Hora decimal de Odoo → «HH:MM»:  9.5 → '09:30'."""
    horas, minutos = divmod(int(round((valor or 0.0) * 60)), 60)
    return '%02d:%02d' % (horas, minutos)


def _hoy():
    """Fecha de hoy en la zona horaria del usuario conectado."""
    return fields.Date.context_today(request.env['upoferia.rrhh.turno'])


def _periodo(desde, hasta):
    """Periodo pedido en la URL; si no viene, la semana actual (de lunes a domingo)."""
    hoy = _hoy()
    desde = _fecha(desde, 'desde') or hoy - timedelta(days=hoy.weekday())
    hasta = _fecha(hasta, 'hasta') or desde + timedelta(days=6)
    if hasta < desde:
        raise PeticionNoValida('«hasta» no puede ser anterior a «desde».')
    if (hasta - desde).days > MAX_DIAS_PERIODO:
        raise PeticionNoValida('El periodo no puede superar los %d días.' % MAX_DIAS_PERIODO)
    return desde, hasta


def _turnos_del_periodo(desde, hasta):
    """Turnos entre dos fechas, ordenados por fecha y hora de inicio."""
    return request.env['upoferia.rrhh.turno'].search(
        [('dFecha', '>=', desde), ('dFecha', '<=', hasta)], order='dFecha, fHoraInicio, id')


def _etiquetas(modelo, campo):
    """Textos de un campo Selection:  {'en_curso': 'En curso', ...}"""
    return dict(request.env[modelo]._fields[campo]._description_selection(request.env))


def _json_error(estado, mensaje):
    return request.make_json_response({'error': mensaje}, status=estado)


def _texto_error(estado, mensaje):
    return request.make_response(mensaje, headers=[('Content-Type', 'text/plain; charset=utf-8')], status=estado)


class RrhhController(http.Controller):

    # -----------------------------------------------------------------------
    # 1. Empleados en JSON
    #    /upoferia/rrhh/empleados?rol=camarero&activo=1&q=ana&limit=20&offset=0
    # -----------------------------------------------------------------------
    @http.route('/upoferia/rrhh/empleados', type='http', auth='user', methods=['GET'])
    def empleados(self, rol=None, activo=None, q=None, limit=None, offset=None, **kwargs):
        try:
            limite = _entero(limit, 'limit', LIMITE_POR_DEFECTO, 1, LIMITE_MAXIMO)
            desplazamiento = _entero(offset, 'offset', 0, 0, 10 ** 9)
            roles = _etiquetas('upoferia.rrhh.empleado', 'sRol')

            # El dominio se construye solo con los filtros que vienen en la URL
            dominio = []
            if rol:
                if rol not in roles:
                    raise PeticionNoValida('Rol no válido. Valores posibles: %s.' % ', '.join(sorted(roles)))
                dominio.append(('sRol', '=', rol))
            if activo not in (None, ''):
                dominio.append(('bActivo', '=', _booleano(activo, 'activo')))
            if q:
                dominio.append(('sNombre', 'ilike', q))

            Empleado = request.env['upoferia.rrhh.empleado']
            total = Empleado.search_count(dominio)
            registros = Empleado.search(dominio, limit=limite, offset=desplazamiento, order='id')
            return request.make_json_response({
                'total': total,
                'limit': limite,
                'offset': desplazamiento,
                'empleados': [{
                    'id': e.id,
                    'nombre': e.sNombre,
                    'puesto': e.sPuesto or '',
                    'rol': e.sRol or '',
                    'rol_texto': roles.get(e.sRol, ''),
                    'activo': e.bActivo,
                } for e in registros],
            })
        except PeticionNoValida as error:
            return _json_error(400, str(error))
        except AccessError:
            return _json_error(403, 'No tienes permiso para consultar los empleados.')

    # -----------------------------------------------------------------------
    # 2. Turnos de un periodo en JSON
    #    /upoferia/rrhh/turnos?desde=2026-12-07&hasta=2026-12-13   (sin parámetros: semana actual)
    # -----------------------------------------------------------------------
    @http.route('/upoferia/rrhh/turnos', type='http', auth='user', methods=['GET'])
    def turnos(self, desde=None, hasta=None, **kwargs):
        try:
            desde, hasta = _periodo(desde, hasta)
            estados = _etiquetas('upoferia.rrhh.turno', 'sEstado')
            turnos = _turnos_del_periodo(desde, hasta)
            return request.make_json_response({
                'desde': fields.Date.to_string(desde),
                'hasta': fields.Date.to_string(hasta),
                'total': len(turnos),
                'turnos': [{
                    'id': t.id,
                    'fecha': fields.Date.to_string(t.dFecha),
                    'dia': DIAS_SEMANA[t.dFecha.weekday()],
                    'hora_inicio': _hora(t.fHoraInicio),
                    'hora_fin': _hora(t.fHoraFin),
                    'duracion': t.fDuracion,
                    'estado': t.sEstado,
                    'estado_texto': estados.get(t.sEstado, ''),
                    'num_empleados': t.iNumEmpleados,
                    'empleados': [{'id': e.id, 'nombre': e.sNombre, 'puesto': e.sPuesto or ''}
                                  for e in t.empleado_ids],
                } for t in turnos],
            })
        except PeticionNoValida as error:
            return _json_error(400, str(error))
        except AccessError:
            return _json_error(403, 'No tienes permiso para consultar los turnos.')

    # -----------------------------------------------------------------------
    # 3. Cuadrante semanal en HTML
    #    /upoferia/rrhh/cuadrante?semana=2026-12-09   (cualquier fecha de la semana; sin parámetro: esta semana)
    #    La página se dibuja con la plantilla QWeb «cuadrante_semanal» (views/RRHH/cuadrante_web.xml).
    # -----------------------------------------------------------------------
    @http.route('/upoferia/rrhh/cuadrante', type='http', auth='user', methods=['GET'])
    def cuadrante(self, semana=None, **kwargs):
        try:
            hoy = _hoy()
            referencia = _fecha(semana, 'semana') or hoy
            lunes = referencia - timedelta(days=referencia.weekday())
            domingo = lunes + timedelta(days=6)

            estados = _etiquetas('upoferia.rrhh.turno', 'sEstado')
            turnos = _turnos_del_periodo(lunes, domingo)
            por_fecha = {}
            for turno in turnos:
                por_fecha.setdefault(turno.dFecha, []).append(turno)

            # Los siete días de la semana, también los que no tienen turnos
            dias = []
            for i in range(7):
                fecha = lunes + timedelta(days=i)
                dias.append({
                    'nombre': DIAS_SEMANA[i],
                    'fecha_texto': fecha.strftime('%d/%m'),
                    'es_hoy': fecha == hoy,
                    'turnos': [{
                        'horario': '%s – %s' % (_hora(t.fHoraInicio), _hora(t.fHoraFin)),
                        'estado_texto': estados.get(t.sEstado, ''),
                        'color': COLOR_ESTADO.get(t.sEstado, 'muted'),
                        'empleados': [{'nombre': e.sNombre or '?', 'puesto': e.sPuesto or ''}
                                      for e in t.empleado_ids.sorted(lambda e: e.sNombre or '')],
                    } for t in por_fecha.get(fecha, [])],
                })

            # request.render dibuja la plantilla QWeb con estas variables
            return request.render('upoferia.cuadrante_semanal', {
                'titulo_semana': 'Semana del %s al %s' % (lunes.strftime('%d/%m/%Y'), domingo.strftime('%d/%m/%Y')),
                'dias': dias,
                'total_turnos': len(turnos),
                'url_anterior': '/upoferia/rrhh/cuadrante?semana=%s' % (lunes - timedelta(days=7)),
                'url_actual': '/upoferia/rrhh/cuadrante',
                'url_siguiente': '/upoferia/rrhh/cuadrante?semana=%s' % (lunes + timedelta(days=7)),
                'url_json': '/upoferia/rrhh/turnos?desde=%s&hasta=%s' % (lunes, domingo),
            })
        except PeticionNoValida as error:
            return _texto_error(400, str(error))
        except AccessError:
            return _texto_error(403, 'No tienes permiso para consultar los turnos.')
