# Autor: Juanjo (Personal - RRHH y Turnos)
"""Datos del informe IF-19 «Turnos por día» (definido en el Anexo II): el listado.

IF-19: turnos de un periodo con los empleados asignados.
    · Parámetro: periodo (desde / hasta), que llega en «data» desde el asistente.
    · Agrupado por fecha (1.º) y ordenado por hora de inicio (2.º); muestra hora de inicio, hora de fin y
      los empleados con su nombre y su puesto.
    · Resumen: número de empleados por turno.

La rejilla empleados × días es el otro documento de IF-19 (informe_cuadrante_turnos.py), de donde se
importan las funciones auxiliares que comparten los dos. La plantilla QWeb de este informe está en
reports/turnos_periodo_report.xml.
"""
from datetime import timedelta

from odoo import api, models

from .informe_cuadrante_turnos import (COLOR_ESTADO, DIAS_SEMANA, _cabecera, _etiqueta, _horario,
                                       _horas_texto, _periodo, _puesto, _turnos_del_periodo)

MAX_DIAS_TODOS = 14      # hasta 14 días se listan todos (también los vacíos); a partir de ahí, solo los que tienen turnos


class ReportTurnosPeriodo(models.AbstractModel):
    _name = 'report.upoferia.upoferia_turnos_periodo_template'
    _description = 'Datos del informe IF-19 Turnos por día'

    @api.model
    def _get_report_values(self, docids, data=None):
        desde, hasta, hoy = _periodo(self, data)
        turnos = _turnos_del_periodo(self, desde, hasta)

        por_fecha = {}
        for turno in turnos:
            por_fecha.setdefault(turno.dFecha, []).append(turno)

        # Si no hay ningún turno, no se dibuja ningún día: la plantilla muestra un único aviso «sin turnos»
        listar_todos = (hasta - desde).days < MAX_DIAS_TODOS
        dias = []
        if turnos:
            fecha = desde
            while fecha <= hasta:
                if listar_todos or fecha in por_fecha:
                    dias.append(self._datos_dia(fecha, por_fecha.get(fecha, []), hoy))
                fecha += timedelta(days=1)

        valores = {
            'doc_ids': docids,
            'doc_model': 'upoferia.rrhh.turno',
            'docs': turnos,
            'dias': dias,
            'resumen': self._resumen(turnos),
        }
        valores.update(_cabecera(desde, hasta, hoy))
        return valores

    # ------------------------------------------------------------------
    def _datos_dia(self, fecha, turnos, hoy):
        """Un día del periodo: cabecera, turnos con sus empleados y subtotales."""
        filas = []
        for turno in turnos:
            filas.append({
                'horario': _horario(turno),
                'duracion_texto': _horas_texto(turno.fDuracion),
                'estado': _etiqueta(turno, 'sEstado'),
                'color': COLOR_ESTADO.get(turno.sEstado, 'muted'),
                'num_empleados': turno.iNumEmpleados,
                'empleados': [{'nombre': e.sNombre or '?', 'puesto': _puesto(e)}
                              for e in turno.empleado_ids.sorted(lambda e: e.sNombre or '')],
            })
        return {
            'titulo': '%s %s' % (DIAS_SEMANA[fecha.weekday()], fecha.strftime('%d/%m/%Y')),
            'es_hoy': fecha == hoy,
            'turnos': filas,
            'num_turnos': len(filas),
            'horas_texto': _horas_texto(sum(t.fDuracion for t in turnos)),
        }

    def _resumen(self, turnos):
        """Resumen del informe: número de empleados por turno y totales del periodo."""
        cuenta = [t.iNumEmpleados for t in turnos]
        asignaciones = sum(cuenta)
        return {
            'turnos': len(turnos),
            'horas_texto': _horas_texto(sum(t.fDuracion for t in turnos)),
            'empleados_distintos': len(turnos.mapped('empleado_ids')),
            'asignaciones': asignaciones,
            'media_texto': _horas_texto(asignaciones / float(len(cuenta))) if cuenta else '0',
            'minimo': min(cuenta) if cuenta else 0,
            'maximo': max(cuenta) if cuenta else 0,
            'sin_cubrir': len([n for n in cuenta if not n]),
        }
