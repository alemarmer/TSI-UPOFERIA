from odoo import models, fields, api

class Fichaje(models.Model):
    _name = 'upoferia.turnos.fichaje'
    _description = 'Fichaje de un trabajador'
    _inherits = {'upoferia.control_accesos.evento_puerta': 'evento_puerta_id'}

    evento_puerta_id = fields.Many2one('upoferia.control_accesos.evento_puerta', string='Evento de puerta', required=True, ondelete='cascade')
    dFechaTurno = fields.Date("Fecha del turno")
    
    sReferenciaNomina = fields.Char("Referencia a la nomina del trabajador")
    
    empleado_id = fields.Many2one('upoferia.rrhh.empleado', string="Empleado", required=True)
    
    @api.constrains('dFechaTurno')
    def _check_fecha_turno(self):
        for record in self:
            if record.dFechaTurno and record.dFechaTurno < fields.Date.today():
                raise models.ValidationError('La fecha del turno no puede ser anterior a la fecha actual.')