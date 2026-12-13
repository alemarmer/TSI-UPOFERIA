from odoo import models, fields, api


class RegistroXp(models.Model):

    _name = 'upoferia.gamificacion.registro_xp'
    _description = 'Registro de experiencia de un socio en una temporada'

    XP_POR_NIVEL = 100  
    name = fields.Char(string="Nombre", compute='_compute_name', store=True)

    iExperienciaAcumulada = fields.Integer(string="Experiencia acumulada", default=0,
                                           help="XP total del socio, incluyendo temporadas anteriores")
    iXpGanada = fields.Integer(string="XP ganada", default=0, help="XP conseguida en esta temporada")
    iNivel = fields.Integer(string="Nivel", compute='_compute_nivel', store=True)
    iProgresoNivel = fields.Integer(string="Progreso al siguiente nivel", compute="_compute_progreso_nivel")
    
    # Relaciones
    temporada_pase_id = fields.Many2one('upoferia.gamificacion.temporada_pase', string="Temporada", required=True,
                                        ondelete='cascade')
    socio_id = fields.Many2one('upoferia.socios.socio', string="Socio", required=True, ondelete='cascade')
    premio_id = fields.Many2one('upoferia.premio', string="Premio de concurso")  # PREMIO (nombre_concurso, puesto_premio)
    clan_id = fields.Many2one(related='socio_id.clan_id', string="Clan", store=True)
    mision_ids = fields.One2many('upoferia.gamificacion.mision', 'registro_xp_id', string="Misiones")
    racha_ids = fields.One2many('upoferia.gamificacion.racha', 'registro_xp_id', string="Rachas")
    recompensa_ids = fields.Many2many('upoferia.gamificacion.recompensa', 'upoferia_registro_xp_recompensa_rel',
                                      'registro_xp_id', 'recompensa_id', string="Recompensas pendientes")

    _sql_constraints = [
        ('natural_uniq', 'UNIQUE(temporada_pase_id, socio_id)', 'El socio ya tiene registro en esa temporada.'),
        ('xp_ganada_positiva', 'CHECK("iXpGanada" >= 0)', 'La XP ganada no puede ser negativa.'),
        ('experiencia_coherente', 'CHECK("iExperienciaAcumulada" >= "iXpGanada")',
         'La experiencia acumulada no puede ser menor que la ganada en la temporada.'),
    ]

    @api.depends('iExperienciaAcumulada')
    def _compute_progreso_nivel(self):
        for record in self:
            xp_del_nivel = record.iExperienciaAcumulada % self.XP_POR_NIVEL
            record.iProgresoNivel = xp_del_nivel * 100 // self.XP_POR_NIVEL

    @api.constrains('recompensa_ids', 'iExperienciaAcumulada')
    def _check_recompensas_alcanzadas(self):
        for record in self:
            for recompensa in record.recompensa_ids:
                if recompensa.iNivelRequerido > record.iNivel:
                    raise models.ValidationError('«%s» requiere el nivel %s y el socio está en el nivel %s.'
                                          % (recompensa.name, recompensa.iNivelRequerido, record.iNivel))

    @api.depends('iExperienciaAcumulada')
    def _compute_nivel(self):
        for record in self:
            record.iNivel = record.iExperienciaAcumulada // self.XP_POR_NIVEL + 1

        @api.depends('socio_id.sNombre', 'temporada_pase_id.name')
        def _compute_name(self):
            for record in self:
                record.name = '%s · %s' % (
                    record.socio_id.sNombre or '',
                    record.temporada_pase_id.name or ''
                )

    def sumar_xp(self, cantidad):
        """Suma XP y concede las recompensas de los niveles que se alcanzan."""
        if cantidad < 0:
            raise models.UserError('No se puede sumar una cantidad negativa de experiencia.')
        for record in self:
            nivel_anterior = record.iNivel
            multiplicador = record.socio_id.tipo_socio_id.fMultiplicadorXP
            xp_obtenida = round(cantidad * multiplicador)
            record.write({'iXpGanada': record.iXpGanada + xp_obtenida, 
                          'iExperienciaAcumulada': record.iExperienciaAcumulada + xp_obtenida,})
            nuevas = self.env['upoferia.gamificacion.recompensa'].search([('iNivelRequerido', '>', nivel_anterior), ('iNivelRequerido', '<=', record.iNivel)])
            record.recompensa_ids = [fields.Command.link(r.id) for r in nuevas]