# Autor: Juanjo (Personal - RRHH y Turnos)
from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import ValidationError

MAX_DIAS_PERIODO = 93      # ≈ 3 meses: evita informes enormes por equivocación


class CuadranteWizard(models.TransientModel):
    """Asistente de los informes de IF-19: «Cuadrante de turnos» y «Turnos por día».

    Un modelo transitorio (TransientModel) es una «ventana de diálogo» cuyos registros se borran solos al cabo
    de un tiempo. Aquí sirve para pedir el parámetro que el Anexo II define para IF-19 (el periodo) y lanzar
    con él uno de los dos informes: el cuadrante (rejilla empleados × días) o el listado de turnos por día.
    Se abre desde el botón «Imprimir cuadrante» del formulario de Turno, desde el panel de personal y desde
    el menú Personal > Cuadrante y turnos (informes).
    """

    _name = 'upoferia.rrhh.cuadrante_wizard'
    _description = 'Asistente de los informes Cuadrante de turnos y Turnos por día (IF-19)'

    dFechaDesde = fields.Date(string="Desde", required=True, default=lambda self: self._lunes_de_esta_semana(),
                              help="Primer día del periodo a imprimir")
    dFechaHasta = fields.Date(string="Hasta", required=True,
                              default=lambda self: self._lunes_de_esta_semana() + timedelta(days=6),
                              help="Último día del periodo a imprimir (incluido)")

    @api.model
    def _lunes_de_esta_semana(self):
        """Por defecto se propone la semana actual, de lunes a domingo (weekday(): lunes = 0)."""
        hoy = fields.Date.context_today(self)
        return hoy - timedelta(days=hoy.weekday())

    # Validaciones
    @api.constrains('dFechaDesde', 'dFechaHasta')
    def _check_periodo(self):
        for asistente in self:
            if not (asistente.dFechaDesde and asistente.dFechaHasta):
                continue          # los campos son obligatorios: Odoo ya avisa de lo que falta
            if asistente.dFechaHasta < asistente.dFechaDesde:
                raise ValidationError('La fecha «Hasta» (%s) no puede ser anterior a la fecha «Desde» (%s).'
                                      % (asistente.dFechaHasta.strftime('%d/%m/%Y'),
                                         asistente.dFechaDesde.strftime('%d/%m/%Y')))
            if (asistente.dFechaHasta - asistente.dFechaDesde).days > MAX_DIAS_PERIODO:
                raise ValidationError('El periodo no puede superar los %d días. Imprime el cuadrante por tramos.'
                                      % MAX_DIAS_PERIODO)

    # Acciones de los botones «Imprimir cuadrante» e «Imprimir turnos»
    def action_imprimir_cuadrante(self):
        """Rejilla de empleados × días del periodo (reports/cuadrante_turnos_report.xml)."""
        return self._imprimir('upoferia.action_upoferia_cuadrante_turnos_report')

    def action_imprimir_turnos(self):
        """Turnos de cada día del periodo con sus empleados (reports/turnos_periodo_report.xml)."""
        return self._imprimir('upoferia.action_upoferia_turnos_periodo_report')

    def _imprimir(self, informe):
        """Lanza el informe pasándole el periodo elegido. Los datos viajan en «data» (fechas como texto)."""
        self.ensure_one()
        datos = {
            'desde': fields.Date.to_string(self.dFechaDesde),
            'hasta': fields.Date.to_string(self.dFechaHasta),
        }
        return self.env.ref(informe).report_action(self, data=datos)