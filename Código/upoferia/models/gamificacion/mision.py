from odoo import models, fields, api

class Mision(models.Model):

    _name = 'upoferia.mision'
    _description = 'Misión del pase de feria'
    _rec_name = 'titulo'

    titulo = fields.Char(string="Título", required=True)
    descripcion = fields.Text(string="Descripción")
    fecha_max = fields.Date(string="Fecha máxima", help="Último día para completar la misión")
    exp_adquirida = fields.Integer(string="Experiencia", default=0, help="XP que otorga al completarla")
    completada = fields.Boolean(string="Completada", default=False, copy=False)

    # Relaciones
    registro_xp_id = fields.Many2one('upoferia.registro_xp', string="Registro de experiencia", required=True,
                                     ondelete='cascade')

    _sql_constraints = [
        ('natural_uniq', 'UNIQUE(registro_xp_id, titulo)', 'El socio ya tiene una misión con ese título.'),
        ('exp_positiva', 'CHECK(exp_adquirida >= 0)', 'La experiencia de la misión no puede ser negativa.'),
    ]

    @api.constrains('titulo')
    def _check_titulo(self):
        for record in self:
            if not record.titulo.strip():
                raise models.ValidationError('El título de la misión no puede estar vacío.')

    @api.constrains('fecha_max', 'registro_xp_id')
    def _check_fecha_max_temporada(self):
        for record in self:
            temporada = record.registro_xp_id.temporada_pase_id
            if record.fecha_max and not (temporada.fecha_inicio <= record.fecha_max <= temporada.fecha_fin):
                raise models.ValidationError('La fecha máxima debe estar dentro de la temporada «%s».' % temporada.nombre)

    def _check_subtipo_unico(self):
        """Una misión es de un único tipo: descubrimiento, evento o social. Lo llaman los tres subtipos."""
        for record in self:
            total = sum(self.env[modelo].search_count([('mision_id', '=', record.id)])
                        for modelo in ('upoferia.mision_descubrimiento', 'upoferia.mision_evento',
                                       'upoferia.mision_social'))
            if total > 1:
                raise models.ValidationError('La misión «%s» solo puede ser de un tipo.' % record.titulo)

    @api.onchange('registro_xp_id')
    def onchange_registro_xp_id(self):
        if self.registro_xp_id and not self.fecha_max:
            self.fecha_max = self.registro_xp_id.temporada_pase_id.fecha_fin

    def action_completar(self):
        """Marca la misión como completada y suma su experiencia (con el multiplicador de la racha, si hay)."""
        hoy = fields.Date.context_today(self)
        for record in self:
            if record.completada:
                raise models.UserError('La misión «%s» ya está completada.' % record.titulo)
            if record.fecha_max and hoy > record.fecha_max:
                raise models.UserError('La misión «%s» venció el %s.' % (record.titulo, record.fecha_max))
            racha = record.registro_xp_id.racha_ids[:1]
            xp = record.exp_adquirida
            if racha:
                dias_transcurridos = (hoy - racha.fecha_inicio).days
                if 0 <= dias_transcurridos < racha.duracion:
                    xp = int(round(record.exp_adquirida * racha.multiplicador_exp))
            record.completada = True
            record.registro_xp_id.sumar_xp(xp)      