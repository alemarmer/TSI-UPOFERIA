# Autor: Juanjo (Personal - RRHH y Turnos)
from odoo import models, fields, api


class FormacionEmpleado(models.Model):

    _name = 'upoferia.rrhh.formacion_empleado'
    _description = 'Formación realizada por un empleado'
    _rec_names_search = ['empleado_id', 'curso_formacion_id']

    fNota = fields.Float(string="Nota", digits=(10, 2), help="Nota sobre 10")

    # Relaciones
    curso_formacion_id = fields.Many2one('upoferia.rrhh.curso_formacion', string="Curso", required=True, ondelete='cascade')
    empleado_id = fields.Many2one('upoferia.rrhh.empleado', string="Empleado", required=True, ondelete='cascade')

    # Calculados
    bAprobado = fields.Boolean(string="Aprobado", compute='_compute_aprobado', store=True)

    _sql_constraints = [
        ('natural_unique', 'UNIQUE(curso_formacion_id, empleado_id)', 'Ese empleado ya está inscrito en el curso.'),
        ('nota_minima', 'CHECK("fNota" IS NULL OR "fNota" >= 0)', 'La nota no puede ser negativa.'),
        ('nota_maxima', 'CHECK("fNota" IS NULL OR "fNota" <= 10)', 'La nota no puede ser superior a 10.'),
    ]

    @api.depends('curso_formacion_id.sNombreCurso', 'empleado_id.sNombre')
    def _compute_display_name(self):
        for record in self:
            record.display_name = '%s – %s' % (record.empleado_id.sNombre or '?', record.curso_formacion_id.sNombreCurso or '?')

    @api.depends('fNota')
    def _compute_aprobado(self):
        for record in self:
            record.bAprobado = record.fNota >= 5.0

    # Validaciones
    @api.constrains('empleado_id')
    def _check_empleado_activo(self):
        for record in self:
            if not record.empleado_id.bActivo:
                raise models.ValidationError('No se puede inscribir en un curso a un empleado de baja (%s).' % record.empleado_id.sNombre)

    @api.constrains('fNota', 'curso_formacion_id')
    def _check_nota_con_duracion(self):
        for record in self:
            if record.fNota and not record.curso_formacion_id.iDuracion:
                raise models.ValidationError('No se puede poner nota en un curso sin duración definida (%s).'
                                      % record.curso_formacion_id.sNombreCurso)

    @api.onchange('fNota')
    def onchange_nota(self):
        if self.fNota and (self.fNota < 0 or self.fNota > 10):
            self.fNota = max(0.0, min(10.0, self.fNota))
            return {
                'warning': {'title': 'Nota fuera de rango', 'message': 'La nota debe estar entre 0 y 10; se ha ajustado.'}
            }

    # Reglas de negocio (capa ORM)
    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'fNota' in fields_list:
            res['fNota'] = 0.0
        return res

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('fNota'):
                vals['fNota'] = round(vals['fNota'], 2)
        return super().create(vals_list)

    def write(self, vals):
        if 'curso_formacion_id' in vals or 'empleado_id' in vals:
            raise models.UserError('No se puede cambiar el curso ni el empleado de una inscripción; crea una nueva.')
        if vals.get('fNota'):
            vals['fNota'] = round(vals['fNota'], 2)
        return super().write(vals)

    def unlink(self):
        for record in self:
            if record.fNota:
                raise models.UserError('No se puede eliminar la inscripción de %s: ya tiene nota.' % record.display_name)
        return super().unlink()

    def copy(self, default=None):
        raise models.UserError('No se puede duplicar una inscripción: cada empleado solo se inscribe una vez por curso.')