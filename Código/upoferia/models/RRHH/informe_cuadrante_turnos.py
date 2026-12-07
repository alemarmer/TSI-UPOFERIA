# Autor: Juanjo (Personal - RRHH y Turnos)
"""Datos del informe IF-19 «Cuadrante de turnos» (definido en el Anexo II).

IF-19: turnos de un periodo con los empleados asignados.
    · Parámetro: periodo (desde / hasta), que llega en «data» desde el asistente.
    · Agrupado por fecha (1.º) y ordenado por hora de inicio (2.º); muestra hora de inicio, hora de fin y
      los empleados con su nombre y su puesto.
    · Resumen: número de empleados por turno.

El modelo es «abstracto»: no crea tabla; Odoo lo busca por su nombre (report.<nombre_del_informe>) y llama a
_get_report_values() para obtener las variables que usa la plantilla QWeb
(report/RRHH/cuadrante_turnos_report.xml). Así la lógica queda en Python y la plantilla solo dibuja.
"""
from datetime import timedelta

from odoo import api, fields, models

DIAS_SEMANA = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
COLOR_ESTADO = {'pendiente': 'warn', 'en_curso': 'info', 'finalizado': 'muted'}
MAX_DIAS_TODOS = 14      # hasta 14 días se listan todos (también los vacíos); a partir de ahí, solo los que tienen turnos


def _hora(valor):
    """Hora decimal de Odoo → «HH:MM»:  9.5 → '09:30'."""
    horas, minutos = divmod(int(round((valor or 0.0) * 60)), 60)
    return '%02d:%02d' % (horas, minutos)


def _horas_texto(valor):
    """Horas con coma decimal y sin ceros sobrantes:  6.0 → '6' ·  7.5 → '7,5'."""
    return ('%.2f' % (valor or 0.0)).rstrip('0').rstrip('.').replace('.', ',')


def _etiqueta(registro, campo):
    """Texto legible de un campo Selection:  'en_curso' → 'En curso'."""
    opciones = dict(registro._fields[campo]._description_selection(registro.env))
    valor = getattr(registro, campo)
    return opciones.get(valor, valor or '')


class ReportCuadranteTurnos(models.AbstractModel):
    _name = 'report.upoferia.report_cuadrante_turnos'
    _description = 'Datos del informe IF-19 Cuadrante de turnos'

    @api.model
    def _get_report_values(self, docids, data=None):
        data = data or {}
        hoy = fields.Date.context_today(self)
        desde = fields.Date.to_date(data.get('desde')) or hoy - timedelta(days=hoy.weekday())
        hasta = fields.Date.to_date(data.get('hasta')) or desde + timedelta(days=6)
        if hasta < desde:
            desde, hasta = hasta, desde

        # Una sola consulta, ya ordenada: primero por fecha y después por hora de inicio (el id desempata)
        turnos = self.env['upoferia.rrhh.turno'].search(
            [('fecha', '>=', desde), ('fecha', '<=', hasta)], order='fecha, hora_inicio, id')

        por_fecha = {}
        for turno in turnos:
            por_fecha.setdefault(turno.fecha, []).append(turno)

        # Si no hay ningún turno, no se dibuja ningún día: la plantilla muestra un único aviso «sin turnos»
        listar_todos = (hasta - desde).days < MAX_DIAS_TODOS
        dias = []
        if turnos:
            fecha = desde
            while fecha <= hasta:
                if listar_todos or fecha in por_fecha:
                    dias.append(self._datos_dia(fecha, por_fecha.get(fecha, []), hoy))
                fecha += timedelta(days=1)

        return {
            'doc_ids': docids,
            'doc_model': 'upoferia.rrhh.turno',
            'docs': turnos,
            'hoy': hoy,
            'hoy_texto': hoy.strftime('%d/%m/%Y'),
            'desde_texto': desde.strftime('%d/%m/%Y'),
            'hasta_texto': hasta.strftime('%d/%m/%Y'),
            'dias_periodo': (hasta - desde).days + 1,
            'dias': dias,
            'resumen': self._resumen(turnos),
            'empleados': self._horas_por_empleado(turnos),
        }

    # ------------------------------------------------------------------
    def _datos_dia(self, fecha, turnos, hoy):
        """Un día del periodo: cabecera, turnos con sus empleados y subtotales."""
        filas = []
        for turno in turnos:
            filas.append({
                'horario': '%s – %s' % (_hora(turno.hora_inicio), _hora(turno.hora_fin)),
                'duracion_texto': _horas_texto(turno.duracion),
                'estado': _etiqueta(turno, 'estado'),
                'color': COLOR_ESTADO.get(turno.estado, 'muted'),
                'num_empleados': turno.num_empleados,
                'empleados': [{'nombre': e.nombre or '?', 'puesto': e.puesto or _etiqueta(e, 'rol')}
                              for e in turno.empleado_ids.sorted(lambda e: e.nombre or '')],
            })
        return {
            'titulo': '%s %s' % (DIAS_SEMANA[fecha.weekday()], fecha.strftime('%d/%m/%Y')),
            'es_hoy': fecha == hoy,
            'turnos': filas,
            'num_turnos': len(filas),
            'horas_texto': _horas_texto(sum(t.duracion for t in turnos)),
        }

    def _resumen(self, turnos):
        """Resumen del informe: número de empleados por turno y totales del periodo."""
        cuenta = [t.num_empleados for t in turnos]
        asignaciones = sum(cuenta)
        return {
            'turnos': len(turnos),
            'horas_texto': _horas_texto(sum(t.duracion for t in turnos)),
            'empleados_distintos': len(turnos.mapped('empleado_ids')),
            'asignaciones': asignaciones,
            'media_texto': _horas_texto(asignaciones / float(len(cuenta))) if cuenta else '0',
            'minimo': min(cuenta) if cuenta else 0,
            'maximo': max(cuenta) if cuenta else 0,
            'sin_cubrir': len([n for n in cuenta if not n]),
        }

    def _horas_por_empleado(self, turnos):
        """Tabla de acumulados: cuántos turnos y horas tiene cada empleado en el periodo (de más a menos)."""
        filas = []
        for empleado in turnos.mapped('empleado_ids'):
            suyos = turnos.filtered(lambda t: empleado in t.empleado_ids)
            filas.append({
                'nombre': empleado.nombre or '?',
                'puesto': empleado.puesto or _etiqueta(empleado, 'rol'),
                'turnos': len(suyos),
                'horas': sum(t.duracion for t in suyos),
            })
        filas.sort(key=lambda f: (-f['horas'], f['nombre']))
        for fila in filas:
            fila['horas_texto'] = _horas_texto(fila['horas'])
        return filas