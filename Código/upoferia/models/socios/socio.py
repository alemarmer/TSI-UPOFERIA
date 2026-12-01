from odoo import models, fields, api
class Socio(models.Model):
    _name = 'upoferia.socios.socio'
    _description = 'Socio de la caseta'
    _inherits = {'upoferia.socios.persona': 'persona_id'}

    persona_id = fields.Many2one('upoferia.socios.persona', string='DNI', required=True, ondelete='cascade')
    tipo_socio_id = fields.Many2one('upoferia.socios.tipo_socio', string="Tipo de socio", required=True)
    invitaciones_ids = fields.One2many('upoferia.socios.invitacion_acceso', 'socio_id', string="Invitaciones")
    beneficiarios_ids = fields.One2many('upoferia.socios.beneficiario', 'socio_id', string="Beneficiarios")
    sClan = fields.Char("Clan del socio")
    
    def action_registrar_cara(self):
        self.ensure_one()
        return self.persona_id.action_registrar_cara()
    
    def btn_crear_invitacion(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Nueva invitación',
            'res_model': 'upoferia.socios.invitacion_acceso',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_socio_id': self.persona_id.id,
                'default_dFechaValidez': fields.Date.to_string(fields.Date.today()),
            },
        }