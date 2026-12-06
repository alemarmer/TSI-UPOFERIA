from odoo import models, fields, api

class ControlAforo(models.Model):
    _name = 'upoferia.control_accesos.control_aforo'
    _description = 'Control de aforo'
    _inherits = {'upoferia.control_accesos.evento_puerta': 'evento_puerta_id'}

    evento_puerta_id = fields.Many2one('upoferia.control_accesos.evento_puerta', string='Evento de puerta', required=True, ondelete='cascade')
    
    iAforoActual = fields.Integer("Aforo actual")
    iAforoMaximo = fields.Integer("Aforo máximo")
    
    @api.constrains('iAforoActual', 'iAforoMaximo')
    def _check_aforo(self):
        for record in self:
            if record.iAforoActual < 0:
                raise models.ValidationError('El aforo actual no puede ser negativo.')
            if record.iAforoMaximo < 0:
                raise models.ValidationError('El aforo máximo no puede ser negativo.')
            if record.iAforoActual > record.iAforoMaximo:
                raise models.ValidationError('El aforo actual no puede ser mayor que el aforo máximo.')