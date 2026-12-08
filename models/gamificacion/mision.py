from odoo import models, fields, api

class Mision(models.Model):

    _name = 'upoferia.gamificacion.mision'
    _description = 'Misión del pase de feria'
    _rec_name = 'sTitulo'

    sTitulo = fields.Char(string="Título", required=True)
    sDescripcion = fields.Text(string="Descripción")
    dFechaMax = fields.Date(string="Fecha máxima", help="Último día para completar la misión")
    iExpAdquirida = fields.Integer(string="Experiencia", default=0, help="XP que otorga al completarla")
    bCompletada = fields.Boolean(string="Completada", default=False, copy=False)

    # Relaciones
    registro_xp_id = fields.Many2one('upoferia.gamificacion.registro_xp', string="Registro de experiencia", required=True,
                                     ondelete='cascade')

    _sql_constraints = [
        ('natural_uniq', 'UNIQUE(registro_xp_id, "sTitulo")', 'El socio ya tiene una misión con ese título.'),
        ('exp_positiva', 'CHECK("iExpAdquirida" >= 0)', 'La experiencia de la misión no puede ser negativa.'),
    ]

    @api.constrains('sTitulo')
    def _check_titulo(self):
        for record in self:
            if not record.sTitulo.strip():
                raise models.ValidationError('El título de la misión no puede estar vacío.')

    @api.constrains('dFechaMax', 'registro_xp_id')
    def _check_fecha_max_temporada(self):
        for record in self:
            temporada = record.registro_xp_id.temporada_pase_id
            if record.dFechaMax and not (temporada.dFechaInicio <= record.dFechaMax <= temporada.dFechaFin):
                raise models.ValidationError('La fecha máxima debe estar dentro de la temporada «%s».' % temporada.sNombre)

    def _check_subtipo_unico(self):
        """Una misión es de un único tipo: descubrimiento, evento o social. Lo llaman los tres subtipos."""
        for record in self:
            total = sum(self.env[modelo].search_count([('mision_id', '=', record.id)])
                        for modelo in ('upoferia.gamificacion.mision_descubrimiento', 'upoferia.gamificacion.mision_evento',
                                       'upoferia.gamificacion.mision_social'))
            if total > 1:
                raise models.ValidationError('La misión «%s» solo puede ser de un tipo.' % record.sTitulo)

    @api.onchange('registro_xp_id')
    def onchange_registro_xp_id(self):
        if self.registro_xp_id and not self.dFechaMax:
            self.dFechaMax = self.registro_xp_id.temporada_pase_id.dFechaFin

    def action_completar(self):
        """Marca la misión como completada y suma su experiencia (con el multiplicador de la racha, si hay)."""
        hoy = fields.Date.context_today(self)
        for record in self:
            if record.bCompletada:
                raise models.UserError('La misión «%s» ya está completada.' % record.sTitulo)
            if record.dFechaMax and hoy > record.dFechaMax:
                raise models.UserError('La misión «%s» venció el %s.' % (record.sTitulo, record.dFechaMax))
            racha = record.registro_xp_id.racha_ids[:1]
            xp = record.iExpAdquirida
            if racha:
                dias_transcurridos = (hoy - racha.dFechaInicio).days
                if 0 <= dias_transcurridos < racha.iDuracion:
                    xp = int(round(record.iExpAdquirida * racha.fMultiplicadorExp))
            record.bCompletada = True
            record.registro_xp_id.sumar_xp(xp)      