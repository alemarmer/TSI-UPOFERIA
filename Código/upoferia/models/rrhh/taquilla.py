# Autor: Juanjo (Personal - RRHH y Turnos)
from odoo import models, fields, api


class Taquilla(models.Model):

    _name = 'upoferia.rrhh.taquilla'
    _description = 'Taquilla del personal'
    _rec_name = 'iNumero'
    _order = 'iNumero'

    iNumero = fields.Integer(string="Número", required=True, help="Número identificativo único de la taquilla")
    sUbicacion = fields.Char(string="Ubicación", size=100)
    sEstado = fields.Selection([('disponible', 'Disponible'),
                               ('ocupada', 'Ocupada'),
                               ('mantenimiento', 'En mantenimiento'),],
                              'Estado', default='disponible')

    # Relaciones
    asignacion_ids = fields.One2many('upoferia.rrhh.asignacion_taquilla', 'taquilla_id', string="Asignaciones")

    # Calculados
    asignacion_vigente_id = fields.Many2one('upoferia.rrhh.asignacion_taquilla', string="Asignación vigente",
                                         compute='_compute_asignacion_vigente', store=True)
    empleado_actual_id = fields.Many2one('upoferia.rrhh.empleado', string="Empleado actual",
                                      related='asignacion_vigente_id.empleado_id', store=True)
    iNumAsignaciones = fields.Integer(string="Nº de asignaciones", compute='_compute_num_asignaciones')

    _sql_constraints = [
        ('numero_unique', 'UNIQUE("iNumero")', 'Ya existe una taquilla con ese número.'),
        ('numero_positivo', 'CHECK("iNumero" > 0)', 'El número de la taquilla debe ser mayor que 0.'),
    ]

    @api.depends('iNumero', 'sUbicacion')
    def _compute_display_name(self):
        for record in self:
            record.display_name = 'Taquilla %s%s' % (record.iNumero, ' (%s)' % record.sUbicacion if record.sUbicacion else '')

    @api.depends('asignacion_ids.dFechaFin')
    def _compute_asignacion_vigente(self):
        for record in self:
            record.asignacion_vigente_id = record.asignacion_ids.filtered(lambda a: not a.dFechaFin)[:1]

    @api.depends('asignacion_ids')
    def _compute_num_asignaciones(self):
        for record in self:
            record.iNumAsignaciones = len(record.asignacion_ids)

    # Validaciones
    @api.constrains('iNumero')
    def _check_numero_maximo(self):
        for record in self:
            if record.iNumero > 999:
                raise models.ValidationError('El número de taquilla no puede superar 999.')

    @api.constrains('sUbicacion')
    def _check_ubicacion(self):
        for record in self:
            if record.sUbicacion and not record.sUbicacion.strip():
                raise models.ValidationError('La ubicación de la taquilla no puede contener solo espacios.')

    @api.constrains('sEstado')
    def _check_estado(self):
        for record in self:
            vigentes = record.asignacion_ids.filtered(lambda a: not a.dFechaFin)
            if vigentes and record.sEstado != 'ocupada':
                raise models.ValidationError('La taquilla %s tiene una asignación vigente: debe estar «Ocupada».' % record.iNumero)
            if not vigentes and record.sEstado == 'ocupada':
                raise models.ValidationError('La taquilla %s no puede estar «Ocupada» sin una asignación vigente.' % record.iNumero)

    @api.onchange('sEstado')
    def onchange_estado(self):
        if self._origin.id and self.sEstado == 'mantenimiento' and self._origin.asignacion_vigente_id:
            return {
                'warning': {
                    'title': 'Taquilla asignada',
                    'message': 'La taquilla tiene una asignación vigente; ciérrala antes de ponerla en mantenimiento.'
                }
            }

    @api.onchange('iNumero')
    def onchange_numero(self):
        if self.iNumero and self.iNumero < 0:
            self.iNumero = abs(self.iNumero)
            return {
                'warning': {'title': 'Número negativo', 'message': 'El número de taquilla debe ser positivo; se ha corregido.'}
            }

    # Reglas de negocio (capa ORM)
    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'iNumero' in fields_list:
            res['iNumero'] = (self.search([], order='iNumero desc', limit=1).iNumero or 0) + 1
        return res

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            # Una taquilla nueva nunca nace ocupada: solo la ocupa una asignación
            if vals.get('sEstado') == 'ocupada':
                vals['sEstado'] = 'disponible'
            if vals.get('sUbicacion'):
                vals['sUbicacion'] = vals['sUbicacion'].strip()
        return super().create(vals_list)

    def write(self, vals):
        if vals.get('sUbicacion'):
            vals['sUbicacion'] = vals['sUbicacion'].strip()
        if 'iNumero' in vals:
            for record in self:
                if record.asignacion_ids and vals['iNumero'] != record.iNumero:
                    raise models.UserError('No se puede renumerar la taquilla %s: ya tiene asignaciones registradas.' % record.iNumero)
        return super().write(vals)

    def unlink(self):
        for record in self:
            if record.asignacion_ids:
                raise models.UserError('No se puede eliminar la taquilla %s: tiene historial de asignaciones. '
                                'Ponla en mantenimiento en su lugar.' % record.iNumero)
        return super().unlink()

    def copy_data(self, default=None):
        default = dict(default or {})
        default.setdefault('sEstado', 'disponible')
        vals_list = super().copy_data(default=default)
        if 'iNumero' not in default:
            # Números consecutivos para que no se repitan al duplicar varias a la vez
            siguiente = (self.search([], order='iNumero desc', limit=1).iNumero or 0) + 1
            for i, vals in enumerate(vals_list):
                vals['iNumero'] = siguiente + i
        return vals_list

    def action_ver_asignaciones(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Asignaciones de la taquilla %s' % self.iNumero,
            'res_model': 'upoferia.rrhh.asignacion_taquilla',
            'view_mode': 'list,form,calendar',
            'domain': [('taquilla_id', '=', self.id)],
            'context': {'default_taquilla_id': self.id},
        }

    def action_poner_mantenimiento(self):
        self.write({'sEstado': 'mantenimiento'})

    def action_poner_disponible(self):
        self.write({'sEstado': 'disponible'})