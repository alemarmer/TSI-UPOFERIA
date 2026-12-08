from odoo import models, fields, api


class MisionSocial(models.Model):

    _name = 'upoferia.gamificacion.mision_social'
    _description = 'Misión social'
    _inherits = {'upoferia.gamificacion.mision': 'mision_id'}
    _rec_name = 'sTitulo'

    mision_id = fields.Many2one('upoferia.gamificacion.mision', string="Misión", required=True, ondelete='cascade')
    sTipoReto = fields.Selection([('invitar', 'Invitar amigos'), ('clan', 'Reunir al clan'),
                                  ('coincidir', 'Coincidir en la caseta')], string="Tipo de reto")
    iContadorPersonas = fields.Integer(string="Personas a reunir", default=2,
                                       help="Número de personas que hay que reunir para completar el reto")

    _sql_constraints = [
        ('mision_id_uniq', 'UNIQUE(mision_id)', 'Esa misión ya tiene datos sociales.'),
        ('contador_positivo', 'CHECK("iContadorPersonas" > 0)', 'El número de personas debe ser mayor que 0.'),
    ]

    @api.constrains('mision_id')
    def _check_tipo_unico(self):
        self.mision_id._check_subtipo_unico()

    @api.constrains('sTipoReto', 'mision_id')
    def _check_reto_clan(self):
        for record in self:
            if record.sTipoReto == 'clan' and not record.registro_xp_id.clan_id:
                raise models.ValidationError(
                    'Para asignar este reto, el registro de experiencia debe tener un clan.'
                )

    def action_completar(self):
        return self.mision_id.action_completar()