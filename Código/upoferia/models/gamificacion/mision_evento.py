from odoo import models, fields, api


class MisionEvento(models.Model):

    _name = 'upoferia.gamificacion.mision_evento'
    _description = 'Misión de evento'
    _inherits = {'upoferia.gamificacion.mision': 'mision_id'}
    _rec_name = 'sTitulo'

    mision_id = fields.Many2one('upoferia.gamificacion.mision', string="Misión", required=True, ondelete='cascade')
    sTipoEvento = fields.Selection([('actuacion', 'Actuación'), ('concurso', 'Concurso'),
                                    ('fiesta', 'Fiesta'), ('otro', 'Otro')], string="Tipo de evento")
    dFecha = fields.Date(string="Fecha del evento")

    _sql_constraints = [
        ('mision_id_uniq', 'UNIQUE(mision_id)', 'Esa misión ya tiene datos de evento.'),
    ]

    @api.constrains('mision_id')
    def _check_tipo_unico(self):
        self.mision_id._check_subtipo_unico()

    @api.constrains('dFecha', 'mision_id')
    def _check_fecha_en_temporada(self):
        for record in self:
            temporada = record.registro_xp_id.temporada_pase_id
            if record.dFecha and not (temporada.dFechaInicio <= record.dFecha <= temporada.dFechaFin):
                raise models.ValidationError('La fecha del evento debe estar dentro de la temporada «%s».' % temporada.sNombre)

    @api.onchange('dFecha')
    def onchange_dFecha(self):
        if self.dFecha and not self.dFechaMax:
            self.dFechaMax = self.dFecha

    def action_completar(self):
        return self.mision_id.action_completar()