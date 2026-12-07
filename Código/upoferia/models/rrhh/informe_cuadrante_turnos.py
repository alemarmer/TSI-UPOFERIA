# Autor: Juanjo (Personal - RRHH y Turnos)
"""Datos del informe IF-19 «Cuadrante de turnos» (definido en el Anexo II): la rejilla.

IF-19 se imprime en dos documentos, los dos desde el asistente del periodo (cuadrante_wizard.py):
    · Cuadrante (este fichero): una tabla por semana, con los empleados en las filas y los días en las
      columnas; en cada celda, el horario de los turnos de ese empleado ese día. Al final, las horas
      acumuladas de cada empleado en el periodo.
    · Turnos (informe_turnos_periodo.py): los turnos de cada día, por hora de inicio, con sus empleados
      y el resumen «número de empleados por turno».

El modelo es «abstracto»: no crea tabla; Odoo lo busca por su nombre (report.<nombre_del_informe>) y llama a
_get_report_values() para obtener las variables que usa la plantilla QWeb
(reports/cuadrante_turnos_report.xml). Así la lógica queda en Python y la plantilla solo dibuja.

Las funciones auxiliares de arriba (periodo, horas, etiquetas) también las usa el informe de turnos.
"""
from datetime import timedelta

from odoo import api, fields, models

DIAS_SEMANA = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
DIAS_CORTOS = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']
COLOR_ESTADO = {'pendiente': 'warn', 'en_curso': 'info', 'finalizado': 'muted'}


def _hora(valor):
    """Hora decimal de Odoo → «HH:MM»:  9.5 → '09:30'."""
    horas, minutos = divmod(int(round((valor or 0.0) * 60)), 60)
    return '%02d:%02d' % (horas, minutos)


def _horario(turno, separador=' – '):
    """Franja de un turno:  '09:00 – 14:00'  (en la rejilla, sin espacios: '09:00–14:00')."""
    return '%s%s%s' % (_hora(turno.fHoraInicio), separador, _hora(turno.fHoraFin))


def _horas_texto(valor):
    """Horas con coma decimal y sin ceros sobrantes:  6.0 → '6' ·  7.5 → '7,5'."""
    return ('%.2f' % (valor or 0.0)).rstrip('0').rstrip('.').replace('.', ',')


def _etiqueta(registro, campo):
    """Texto legible de un campo Selection:  'en_curso' → 'En curso'."""
    opciones = dict(registro._fields[campo]._description_selection(registro.env))
    valor = getattr(registro, campo)
    return opciones.get(valor, valor or '')


def _puesto(empleado):
    """Puesto del empleado; si no lo tiene, su rol."""
    return empleado.sPuesto or _etiqueta(empleado, 'sRol')


def _periodo(modelo, data):
    """Periodo que llega en «data» desde el asistente → (desde, hasta, hoy).
    Sin datos (por ejemplo, al previsualizar la plantilla), la semana actual de lunes a domingo."""
    data = data or {}
    hoy = fields.Date.context_today(modelo)
    desde = fields.Date.to_date(data.get('desde')) or hoy - timedelta(days=hoy.weekday())
    hasta = fields.Date.to_date(data.get('hasta')) or desde + timedelta(days=6)
    if hasta < desde:
        desde, hasta = hasta, desde
    return desde, hasta, hoy


def _turnos_del_periodo(modelo, desde, hasta):
    """Una sola consulta, ya ordenada: primero por fecha y después por hora de inicio (el id desempata)."""
    return modelo.env['upoferia.rrhh.turno'].search(
        [('dFecha', '>=', desde), ('dFecha', '<=', hasta)], order='dFecha, fHoraInicio, id')


def _cabecera(desde, hasta, hoy):
    """Variables comunes de la cabecera de los dos informes."""
    return {
        'hoy': hoy,
        'hoy_texto': hoy.strftime('%d/%m/%Y'),
        'desde_texto': desde.strftime('%d/%m/%Y'),
        'hasta_texto': hasta.strftime('%d/%m/%Y'),
        'dias_periodo': (hasta - desde).days + 1,
    }


class ReportCuadranteTurnos(models.AbstractModel):
    _name = 'report.upoferia.upoferia_cuadrante_turnos_template'
    _description = 'Datos del informe IF-19 Cuadrante de turnos (rejilla empleados × días)'

    @api.model
    def _get_report_values(self, docids, data=None):
        desde, hasta, hoy = _periodo(self, data)
        turnos = _turnos_del_periodo(self, desde, hasta)
        empleados = turnos.mapped('empleado_ids').sorted(lambda e: (e.sNombre or '').lower())

        # Turnos de cada celda de la rejilla: {(id del empleado, fecha): [turnos ya ordenados por hora]}
        por_celda = {}
        sin_cubrir = {}
        for turno in turnos:
            for empleado in turno.empleado_ids:
                por_celda.setdefault((empleado.id, turno.dFecha), []).append(turno)
            if not turno.empleado_ids:
                sin_cubrir.setdefault(turno.dFecha, []).append(turno)

        # Semanas de lunes a domingo que tocan el periodo; las que no tienen ningún turno no se imprimen
        semanas = []
        lunes = desde - timedelta(days=desde.weekday())
        while lunes <= hasta:
            semana = self._datos_semana(lunes, desde, hasta, hoy, empleados, por_celda, sin_cubrir)
            if semana['num_turnos']:
                semanas.append(semana)
            lunes += timedelta(days=7)

        acumulado = self._horas_por_empleado(turnos, empleados)
        horas_asignadas = sum(fila['horas'] for fila in acumulado)
        valores = {
            'doc_ids': docids,
            'doc_model': 'upoferia.rrhh.turno',
            'docs': turnos,
            'semanas': semanas,
            'empleados': acumulado,
            'resumen': {
                'empleados': len(empleados),
                'turnos': len(turnos),
                'horas_texto': _horas_texto(horas_asignadas),
                'media_texto': _horas_texto(horas_asignadas / len(empleados)) if empleados else '0',
                'sin_cubrir': sum(len(lista) for lista in sin_cubrir.values()),
            },
        }
        valores.update(_cabecera(desde, hasta, hoy))
        return valores

    # ------------------------------------------------------------------
    def _datos_semana(self, lunes, desde, hasta, hoy, empleados, por_celda, sin_cubrir):
        """Una tabla de la rejilla: 7 columnas (lunes a domingo) y una fila por empleado del periodo
        (si un empleado no trabaja esa semana, su fila sale vacía: es su descanso).
        Cada columna lleva una clase CSS: «upo-col-fuera» si el día cae fuera del periodo (gris y vacía)
        y «upo-col-hoy» si es hoy (resaltada)."""
        dias = []
        for i in range(7):
            fecha = lunes + timedelta(days=i)
            en_periodo = desde <= fecha <= hasta
            dias.append({
                'fecha': fecha,
                'nombre': DIAS_CORTOS[i],
                'fecha_texto': fecha.strftime('%d/%m'),
                'en_periodo': en_periodo,
                'clase': 'upo-col-fuera' if not en_periodo else ('upo-col-hoy' if fecha == hoy else ''),
            })

        filas = []
        personas = [0] * 7          # empleados distintos que trabajan cada día
        turnos_semana = set()
        for empleado in empleados:
            celdas = []
            horas = 0.0
            for i, dia in enumerate(dias):
                suyos = por_celda.get((empleado.id, dia['fecha']), [])
                horas += sum(t.fDuracion for t in suyos)
                turnos_semana.update(t.id for t in suyos)
                personas[i] += 1 if suyos else 0
                celdas.append({
                    'clase': dia['clase'],
                    'en_periodo': dia['en_periodo'],
                    'horarios': [_horario(t, '–') for t in suyos],
                })
            filas.append({
                'nombre': empleado.sNombre or '?',
                'puesto': _puesto(empleado),
                'celdas': celdas,
                'horas': horas,
                'horas_texto': _horas_texto(horas),
            })

        # Turnos sin ningún empleado: no tienen fila propia; se listan en una fila de aviso al pie de la tabla
        huecos = [{'clase': dia['clase'], 'horarios': [_horario(t, '–') for t in sin_cubrir.get(dia['fecha'], [])]}
                  for dia in dias]
        num_huecos = sum(len(hueco['horarios']) for hueco in huecos)

        return {
            'titulo': 'Semana del %s al %s' % (lunes.strftime('%d/%m/%Y'),
                                               (lunes + timedelta(days=6)).strftime('%d/%m/%Y')),
            'dias': dias,
            'filas': filas,
            'huecos': huecos if num_huecos else [],
            'pie': [{'clase': dia['clase'], 'personas': personas[i] if dia['en_periodo'] else ''}
                    for i, dia in enumerate(dias)],
            'num_turnos': len(turnos_semana) + num_huecos,
            'horas_texto': _horas_texto(sum(fila['horas'] for fila in filas)),
        }

    def _horas_por_empleado(self, turnos, empleados):
        """Tabla de acumulados: cuántos turnos y horas tiene cada empleado en el periodo (de más a menos)."""
        filas = []
        for empleado in empleados:
            suyos = turnos.filtered(lambda t: empleado in t.empleado_ids)
            filas.append({
                'nombre': empleado.sNombre or '?',
                'puesto': _puesto(empleado),
                'turnos': len(suyos),
                'horas': sum(t.fDuracion for t in suyos),
            })
        filas.sort(key=lambda f: (-f['horas'], f['nombre']))
        for fila in filas:
            fila['horas_texto'] = _horas_texto(fila['horas'])
        return filas
