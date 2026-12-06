from odoo import models, fields, api
class InvitacionAcceso(models.Model):
    _name = 'upoferia.socios.invitacion_acceso'
    _description = 'Invitación de acceso'

    socio_id = fields.Many2one('upoferia.socios.socio', string='Socio', required=True, ondelete='cascade')
    persona_id = fields.Many2one('upoferia.socios.persona', string='Invitado', required=True, ondelete='cascade')
    dFechaValidez = fields.Date("Fecha de validez", default=fields.Datetime.now)
    binImagenQR = fields.Binary("Código QR", related='persona_id.binImagenQR', readonly=True)
    sQrNombre = fields.Char("Nombre del archivo QR", related='persona_id.sQrNombre', readonly=True)

    @api.constrains('dFechaValidez')
    def _check_fecha_validez(self):
        for record in self:
            if record.dFechaValidez and record.dFechaValidez < fields.Date.today():
                raise models.ValidationError('La fecha de validez no puede ser anterior a la fecha actual.')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            socio = self.env['upoferia.socios.socio'].search(
                [('persona_id', '=', vals.get('socio_id'))], limit=1)
            if socio:
                vigentes = len(self.search([
                    ('socio_id', '=', vals['socio_id']),
                    ('dFechaValidez', '>=', fields.Date.today()),
                ]))
                if vigentes >= socio.tipo_socio_id.iNumInvitaciones:
                    raise models.ValidationError( f"El socio ya tiene {vigentes} invitaciones vigentes, el máximo de su tipo es {socio.tipo_socio_id.iNumInvitaciones}.")
        return super().create(vals_list)
    
    def action_eliminar_caducadas(self):
        caducadas = self.search([('dFechaValidez', '<', fields.Date.today())])
        total = len(caducadas)
        caducadas.unlink()
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Invitaciones',
                'message': f'Se han eliminado {total} invitaciones caducadas.',
                'type': 'success',
            },
            'next': {'type': 'ir.actions.client', 'tag': 'reload'},
        }