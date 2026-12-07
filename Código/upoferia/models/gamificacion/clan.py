from odoo import models, fields, api

class Clan(models.Model):

    _name = 'upoferia.gamificacion.clan'
    _description = 'Clan del pase de feria'
    _rec_name = 'sNombre'

    sNombre = fields.Char(string="Nombre", required=True, help="Nombre único del clan")
    dFechaCreacion = fields.Date(string="Fecha de creación", default=fields.Date.context_today)
    iExperienciaTotal = fields.Integer(string="Experiencia total", compute='_compute_experiencia_total', store=True,
                                       help="Suma de la experiencia ganada por los socios del clan")

    # Relaciones
    lider_id = fields.Many2one('upoferia.socios.socio', string="Líder")
    socio_ids = fields.One2many('upoferia.socios.socio', 'clan_id', string="Miembros") 
    registro_xp_ids = fields.One2many('upoferia.gamificacion.registro_xp', 'clan_id', string="Experiencia de sus socios")
    temporada_pase_ids = fields.Many2many('upoferia.gamificacion.temporada_pase', 'upoferia_clan_temporada_pase_rel',
                                          'clan_id', 'temporada_pase_id', string="Temporadas")

    _sql_constraints = [
        ('sNombre_unique', 'UNIQUE("sNombre")', 'Ya existe un clan con ese nombre.'),
        ('lider_id_uniq', 'UNIQUE(lider_id)', 'Ese socio ya es líder de otro clan.'),
    ]

    @api.constrains('sNombre')
    def _check_sNombre(self):
        for record in self:
            if not record.sNombre.strip():
                raise models.ValidationError('El nombre del clan no puede estar vacío.')

    @api.depends('registro_xp_ids.iXpGanada')
    def _compute_experiencia_total(self):
        for record in self:
            record.iExperienciaTotal = sum(record.registro_xp_ids.mapped('iXpGanada'))