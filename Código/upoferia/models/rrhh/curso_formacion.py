# Autor: Juanjo (Personal - RRHH y Turnos)
from odoo import models, fields, api


class CursoFormacion(models.Model):

    _name = 'upoferia.rrhh.curso_formacion'
    _description = 'Curso de formación'
    _rec_name = 'sNombreCurso'
    _order = 'sNombreCurso'

    sNombreCurso = fields.Char(string="Nombre del curso", size=100, required=True, help="Identificador único del curso")
    iDuracion = fields.Integer(string="Duración (horas)")
    sFormador = fields.Char(string="Formador", size=100)

    # Relaciones
    formacion_ids = fields.One2many('upoferia.rrhh.formacion_empleado', 'curso_formacion_id', string="Participantes")

    # Calculados
    iNumParticipantes = fields.Integer(string="Nº de participantes", compute='_compute_estadisticas', store=True)
    fNotaMedia = fields.Float(string="Nota media", compute='_compute_estadisticas', store=True, digits=(10, 2))

    _sql_constraints = [
        ('nombre_unique', 'UNIQUE("sNombreCurso")', 'Ya existe un curso con ese nombre.'),
        ('duracion_positiva', 'CHECK("iDuracion" IS NULL OR "iDuracion" >= 0)', 'La duración del curso no puede ser negativa.'),
    ]

    @api.depends('formacion_ids', 'formacion_ids.fNota')
    def _compute_estadisticas(self):
        for record in self:
            notas = record.formacion_ids.filtered(lambda f: f.fNota).mapped('fNota')
            record.iNumParticipantes = len(record.formacion_ids)
            record.fNotaMedia = sum(notas) / len(notas) if notas else 0.0

    # Validaciones
    @api.constrains('sNombreCurso')
    def _check_nombre(self):
        for record in self:
            if not record.sNombreCurso.strip():
                raise models.ValidationError('El nombre del curso no puede estar vacío.')

    @api.constrains('iDuracion')
    def _check_duracion(self):
        for record in self:
            if record.iDuracion and record.iDuracion > 500:
                raise models.ValidationError('Un curso de %d horas no es razonable; revisa la duración (máx. 500 h).' % record.iDuracion)

    @api.constrains('sFormador')
    def _check_formador(self):
        for record in self:
            if record.sFormador and not any(c.isalpha() for c in record.sFormador):
                raise models.ValidationError('El nombre del formador debe contener letras.')

    @api.constrains('formacion_ids')
    def _check_aforo(self):
        for record in self:
            if len(record.formacion_ids) > 50:
                raise models.ValidationError('El curso «%s» no puede tener más de 50 participantes.' % record.sNombreCurso)

    @api.onchange('iDuracion')
    def onchange_duracion(self):
        if self.iDuracion and self.iDuracion < 0:
            self.iDuracion = abs(self.iDuracion)
            return {
                'warning': {'title': 'Duración negativa', 'message': 'La duración se guarda siempre en positivo.'}
            }

    @api.onchange('sNombreCurso')
    def onchange_nombre(self):
        if self.sNombreCurso:
            self.sNombreCurso = self.sNombreCurso.strip()

    # Reglas de negocio (capa ORM)
    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'iDuracion' in fields_list:
            res['iDuracion'] = 8
        return res

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('sNombreCurso'):
                vals['sNombreCurso'] = vals['sNombreCurso'].strip()
            if vals.get('sFormador'):
                vals['sFormador'] = vals['sFormador'].strip().title()
        return super().create(vals_list)

    def write(self, vals):
        if vals.get('sNombreCurso'):
            vals['sNombreCurso'] = vals['sNombreCurso'].strip()
        if vals.get('sFormador'):
            vals['sFormador'] = vals['sFormador'].strip().title()
        if 'iDuracion' in vals:
            for record in self:
                if record.iNumParticipantes and vals['iDuracion'] != record.iDuracion:
                    raise models.UserError('No se puede cambiar la duración de «%s»: ya tiene %d participantes.'
                                    % (record.sNombreCurso, record.iNumParticipantes))
        return super().write(vals)

    def unlink(self):
        for record in self:
            if record.formacion_ids.filtered('fNota'):
                raise models.UserError('No se puede eliminar el curso «%s»: hay empleados con nota registrada.' % record.sNombreCurso)
        return super().unlink()

    def copy_data(self, default=None):
        vals_list = super().copy_data(default=default)
        if 'sNombreCurso' not in (default or {}):
            for record, vals in zip(self, vals_list):
                vals['sNombreCurso'] = '%s (copia)' % record.sNombreCurso
        return vals_list