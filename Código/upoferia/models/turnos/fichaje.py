from odoo import models, fields, api

class Fichaje(models.Model):
    _name = 'upoferia.turnos.fichaje'
    _description = 'Fichaje de un trabajador'
    _inherits = {'upoferia.control_accesos.evento_puerta': 'evento_puerta_id'}

    evento_puerta_id = fields.Many2one('upoferia.control_accesos.evento_puerta', string='Evento de puerta', required=True, ondelete='cascade')
    turno_id = fields.Many2one('upoferia.rrhh.turno', string="Turno")  # TURNO (fecha_turno, hora_inicio_turno)
    dFechaTurno = fields.Date("Fecha del turno", related='turno_id.dFecha', store=True)

    sReferenciaNomina = fields.Char("Referencia a la nomina del trabajador")
    nomina_id = fields.Many2one('upoferia.movimiento', string="Nómina")  # MOVIMIENTO (referencia_nomina)

    empleado_id = fields.Many2one('upoferia.rrhh.empleado', string="Empleado")