# Autor: Juanjo (Personal - RRHH y Turnos)
from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import ValidationError

MAX_DIAS_PERIODO = 93      # ≈ 3 meses: evita informes enormes por equivocación


class CuadranteWizard(models.TransientModel):
    """Asistente del informe IF-19 «Cuadrante de turnos».

    Un modelo transitorio (TransientModel) es una «ventana de diálogo» cuyos registros se borran solos al cabo
    de un tiempo. Aquí sirve para pedir el parámetro que el Anexo II define para IF-19 (el periodo) y lanzar
    el informe con él. Se abre desde el botón «Imprimir cuadrante» del formulario de Turno y desde el menú
    Personal > Cuadrante de turnos.
    """

    _name = 'upoferia.rrhh.cuadrante_wizard'
    _description = 'Asistente del informe Cuadrante de turnos (IF-19)'

    fecha_desde = fields.Date(string="Desde", required=True, default=lambda self: self._lunes_de_esta_semana(),
                              help="Primer día del periodo a imprimir")
    fecha_hasta = fields.Date(string="Hasta", required=True,
                              default=lambda self: self._lunes_de_esta_semana() + timedelta(days=6),
                              help="Último día del periodo a imprimir (incluido)")

    @api.model
    def _lunes_de_esta_semana(self):
        """Por defecto se propone la semana actual, de lunes a domingo (weekday(): lunes = 0)."""
        hoy = fields.Date.context_today(self)
        return hoy - timedelta(days=hoy.weekday())

    # Validaciones
    @api.constrains('fecha_desde', 'fecha_hasta')
    def _check_periodo(self):
        for asistente in self:
            if not (asistente.fecha_desde and asistente.fecha_hasta):
                continue          # los campos son obligatorios: Odoo ya avisa de lo que falta
            if asistente.fecha_hasta < asistente.fecha_desde:
                raise ValidationError('La fecha «Hasta» (%s) no puede ser anterior a la fecha «Desde» (%s).'
                                      % (asistente.fecha_hasta.strftime('%d/%m/%Y'),
                                         asistente.fecha_desde.strftime('%d/%m/%Y')))
            if (asistente.fecha_hasta - asistente.fecha_desde).days > MAX_DIAS_PERIODO:
                raise ValidationError('El periodo no puede superar los %d días. Imprime el cuadrante por tramos.'
                                      % MAX_DIAS_PERIODO)

    # Acción del botón «Imprimir»
    def action_imprimir(self):
        """Lanza el informe pasándole el periodo elegido. Los datos viajan en «data» (fechas como texto)."""
        self.ensure_one()
        datos = {
            'desde': fields.Date.to_string(self.fecha_desde),
            'hasta': fields.Date.to_string(self.fecha_hasta),
        }
        return self.env.ref('upoferia.action_report_cuadrante_turnos').report_action(self, data=datos)