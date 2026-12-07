from odoo import models, fields, api
from datetime import timedelta


class TemporadaPase(models.Model):

    _name = 'upoferia.gamificacion.temporada_pase'
    _description = 'Temporada del pase de feria'
    _rec_name = 'sNombre'

    sNombre = fields.Char(string="Nombre", required=True, help="Nombre de la edición, por ejemplo «Feria 2026»")
    dFechaInicio = fields.Date(string="Fecha de inicio", required=True)
    dFechaFin = fields.Date(string="Fecha de fin", required=True)

    # Relaciones
    registro_xp_ids = fields.One2many('upoferia.gamificacion.registro_xp', 'temporada_pase_id', string="Registros de experiencia")
    clan_ids = fields.Many2many('upoferia.gamificacion.clan', 'upoferia_clan_temporada_pase_rel',
                                'temporada_pase_id', 'clan_id', string="Clanes participantes")

    _sql_constraints = [
        ('nombre_unique', 'UNIQUE("sNombre")', 'Ya existe una temporada con ese nombre.'),
        ('fechas_orden', 'CHECK("dFechaFin" >= "dFechaInicio")', 'La fecha de fin no puede ser anterior a la de inicio.'),
    ]

    @api.constrains('sNombre')
    def _check_sNombre(self):
        for record in self:
            if not record.sNombre.strip():
                raise models.ValidationError('El nombre de la temporada no puede estar vacío.')

    @api.constrains('dFechaInicio', 'dFechaFin')
    def _check_solapamiento(self):
        for record in self:
            solapada = self.search([('id', '!=', record.id),
                                    ('dFechaInicio', '<=', record.dFechaFin),
                                    ('dFechaFin', '>=', record.dFechaInicio)], limit=1)
            if solapada:
                raise models.ValidationError('La temporada se solapa con «%s».' % solapada.sNombre)

    @api.onchange('dFechaInicio')
    def onchange_dFechaInicio(self):
        if self.dFechaInicio and not self.dFechaFin:
            self.dFechaFin = self.dFechaInicio + timedelta(days=30)