# Autor: Juanjo (Personal - RRHH y Turnos)
from odoo import models, fields, api


class Ausencia(models.Model):

    _name = 'upoferia.rrhh.ausencia'
    _description = 'Ausencia de un empleado'
    _rec_names_search = ['empleado_id']
    _order = 'dFechaDesde desc'

    dFechaDesde = fields.Date(string="Desde", required=True, default=fields.Date.context_today)
    dFechaHasta = fields.Date(string="Hasta")
    sEstado = fields.Selection([('pendiente', 'Pendiente'),
                               ('aprobada', 'Aprobada'),
                               ('rechazada', 'Rechazada'),],
                              'Estado', default='pendiente')
    sMotivo = fields.Text(string="Motivo")

    # Relaciones
    empleado_id = fields.Many2one('upoferia.rrhh.empleado', string="Empleado", required=True, ondelete='cascade')

    # Calculados
    iDias = fields.Integer(string="Días", compute='_compute_dias', store=True)

    _sql_constraints = [
        ('natural_unique', 'UNIQUE(empleado_id, "dFechaDesde")', 'Ese empleado ya tiene una ausencia que empieza ese día.'),
        ('fechas_check', 'CHECK("dFechaHasta" IS NULL OR "dFechaHasta" >= "dFechaDesde")',
         'La fecha de fin de la ausencia no puede ser anterior a la de inicio.'),
    ]

    @api.depends('empleado_id.sNombre', 'dFechaDesde', 'dFechaHasta')
    def _compute_display_name(self):
        for record in self:
            record.display_name = '%s: %s → %s' % (record.empleado_id.sNombre or '?', record.dFechaDesde or '?',
                                                  record.dFechaHasta or 'sin fin')

    @api.depends('dFechaDesde', 'dFechaHasta')
    def _compute_dias(self):
        for record in self:
            record.iDias = ((record.dFechaHasta or record.dFechaDesde) - record.dFechaDesde).days + 1 if record.dFechaDesde else 0

    # Validaciones
    @api.constrains('empleado_id', 'dFechaDesde', 'dFechaHasta')
    def _check_solape(self):
        for record in self.filtered(lambda r: r.sEstado != 'rechazada'):
            fin = record.dFechaHasta or record.dFechaDesde
            otras = self.search([('empleado_id', '=', record.empleado_id.id), ('id', '!=', record.id),
                                 ('sEstado', '!=', 'rechazada'), ('dFechaDesde', '<=', fin)])
            for otra in otras:
                if (otra.dFechaHasta or otra.dFechaDesde) >= record.dFechaDesde:
                    raise models.ValidationError('La ausencia se solapa con otra del mismo empleado (%s).' % otra.display_name)

    @api.constrains('sEstado', 'sMotivo')
    def _check_motivo_rechazo(self):
        for record in self:
            if record.sEstado == 'rechazada' and not (record.sMotivo or '').strip():
                raise models.ValidationError('Una ausencia rechazada debe indicar el motivo del rechazo.')

    @api.constrains('empleado_id')
    def _check_empleado_activo(self):
        for record in self:
            if not record.empleado_id.bActivo:
                raise models.ValidationError('No se pueden registrar ausencias a un empleado de baja (%s).' % record.empleado_id.sNombre)

    @api.constrains('dFechaDesde', 'dFechaHasta')
    def _check_duracion_maxima(self):
        for record in self:
            if record.iDias > 365:
                raise models.ValidationError('Una ausencia no puede durar más de un año.')

    @api.constrains('sEstado', 'empleado_id', 'dFechaDesde', 'dFechaHasta')
    def _check_turnos_asignados(self):
        for record in self.filtered(lambda r: r.sEstado == 'aprobada'):
            turnos = self.env['upoferia.rrhh.turno'].search([('empleado_ids', 'in', record.empleado_id.ids),
                                                        ('dFecha', '>=', record.dFechaDesde),
                                                        ('dFecha', '<=', record.dFechaHasta or record.dFechaDesde)])
            if turnos:
                raise models.ValidationError('No se puede aprobar: %s tiene turnos asignados en esas fechas (%s).'
                                      % (record.empleado_id.sNombre, ', '.join(turnos.mapped('display_name'))))

    @api.onchange('dFechaDesde')
    def onchange_fecha_desde(self):
        if self.dFechaDesde and (not self.dFechaHasta or self.dFechaHasta < self.dFechaDesde):
            self.dFechaHasta = self.dFechaDesde

    @api.onchange('sEstado')
    def onchange_estado(self):
        if self.sEstado == 'rechazada' and not self.sMotivo:
            return {'warning': {'title': 'Falta el motivo', 'message': 'Indica el motivo del rechazo.'}}

    # Reglas de negocio (capa ORM)
    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'sEstado' in fields_list:
            res['sEstado'] = 'pendiente'
        return res

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            vals['sEstado'] = 'pendiente' if vals.get('sEstado') == 'aprobada' else vals.get('sEstado', 'pendiente')
            if vals.get('sMotivo'):
                vals['sMotivo'] = vals['sMotivo'].strip()
        return super().create(vals_list)

    def write(self, vals):
        if {'dFechaDesde', 'dFechaHasta', 'empleado_id'} & set(vals):
            for record in self:
                if record.sEstado == 'aprobada':
                    raise models.UserError('No se pueden cambiar las fechas de una ausencia ya aprobada.')
        return super().write(vals)

    def unlink(self):
        hoy = fields.Date.context_today(self)
        for record in self:
            if record.sEstado == 'aprobada' and record.dFechaDesde <= hoy:
                raise models.UserError('No se puede eliminar una ausencia aprobada que ya ha comenzado.')
        return super().unlink()

    def copy(self, default=None):
        default = dict(default or {})
        default.update({'sEstado': 'pendiente', 'dFechaDesde': fields.Date.context_today(self), 'dFechaHasta': False})
        return super().copy(default)

    def action_aprobar(self):
        self.write({'sEstado': 'aprobada'})

    def action_rechazar(self):
        self.write({'sEstado': 'rechazada'})