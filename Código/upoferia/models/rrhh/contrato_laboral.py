# Autor: Juanjo (Personal - RRHH y Turnos)
from odoo import models, fields, api
from datetime import timedelta


class ContratoLaboral(models.Model):

    _name = 'upoferia.rrhh.contrato_laboral'
    _description = 'Contrato laboral'
    _rec_names_search = ['empleado_id']
    _order = 'dFechaInicio desc'

    dFechaInicio = fields.Date(string="Fecha de inicio", required=True, default=fields.Date.context_today)
    dFechaFin = fields.Date(string="Fecha de fin")
    sTipoContrato = fields.Selection([('indefinido', 'Indefinido'),
                                      ('temporal', 'Temporal'),
                                      ('obra', 'Por obra o servicio'),
                                      ('fijo_discontinuo', 'Fijo discontinuo'),],
                                     'Tipo de contrato', default='temporal')
    fPrecioHora = fields.Float(string="Precio por hora", digits=(10, 2), help="Base del cálculo de la nómina (RN-20)")

    # Relaciones
    empleado_id = fields.Many2one('upoferia.rrhh.empleado', string="Empleado", required=True, ondelete='cascade')
    despido_ids = fields.One2many('upoferia.rrhh.despido', 'contrato_laboral_id', string="Despido")

    # Calculados
    bTieneDespido = fields.Boolean(string="Con despido", compute='_compute_tiene_despido', store=True)
    bVigente = fields.Boolean(string="Vigente", compute='_compute_vigente')

    _sql_constraints = [
        ('natural_unique', 'UNIQUE(empleado_id, "dFechaInicio")', 'Ese empleado ya tiene un contrato que empieza ese día.'),
        ('fechas_check', 'CHECK("dFechaFin" IS NULL OR "dFechaFin" >= "dFechaInicio")',
         'La fecha de fin del contrato no puede ser anterior a la de inicio.'),
        ('precio_hora_check', 'CHECK("fPrecioHora" IS NULL OR "fPrecioHora" >= 0)', 'El precio por hora no puede ser negativo.'),
    ]

    @api.depends('empleado_id.sNombre', 'dFechaInicio')
    def _compute_display_name(self):
        for record in self:
            record.display_name = 'Contrato de %s (%s)' % (record.empleado_id.sNombre or '?', record.dFechaInicio or '?')

    @api.depends('despido_ids')
    def _compute_tiene_despido(self):
        for record in self:
            record.bTieneDespido = bool(record.despido_ids)

    def _compute_vigente(self):
        hoy = fields.Date.context_today(self)
        for record in self:
            record.bVigente = record.dFechaInicio <= hoy and (not record.dFechaFin or record.dFechaFin >= hoy) if record.dFechaInicio else False

    # Validaciones
    @api.constrains('empleado_id', 'dFechaInicio', 'dFechaFin')
    def _check_solape_contratos(self):
        for record in self:
            otros = self.search([('empleado_id', '=', record.empleado_id.id), ('id', '!=', record.id)])
            for otro in otros:
                fin_a = record.dFechaFin or fields.Date.to_date('9999-12-31')
                fin_b = otro.dFechaFin or fields.Date.to_date('9999-12-31')
                if record.dFechaInicio <= fin_b and otro.dFechaInicio <= fin_a:
                    raise models.ValidationError('El contrato se solapa con otro del mismo empleado (%s).' % otro.display_name)

    @api.constrains('sTipoContrato', 'dFechaFin')
    def _check_fecha_fin_temporal(self):
        for record in self:
            if record.sTipoContrato in ('temporal', 'obra') and not record.dFechaFin and not record.despido_ids:
                raise models.ValidationError('Un contrato «%s» debe indicar la fecha de fin.'
                                      % dict(self._fields['sTipoContrato'].selection).get(record.sTipoContrato))

    @api.constrains('despido_ids')
    def _check_un_despido(self):
        for record in self:
            if len(record.despido_ids) > 1:
                raise models.ValidationError('Un contrato solo puede tener un despido (RN-67).')

    @api.constrains('fPrecioHora')
    def _check_precio_hora_maximo(self):
        for record in self:
            if record.fPrecioHora > 200:
                raise models.ValidationError('El precio por hora (%.2f) parece excesivo; revísalo.' % record.fPrecioHora)

    @api.constrains('empleado_id')
    def _check_empleado_activo(self):
        for record in self:
            if not record.empleado_id.bActivo:
                raise models.ValidationError('No se puede hacer un contrato a un empleado de baja (%s).' % record.empleado_id.sNombre)

    @api.onchange('sTipoContrato', 'dFechaInicio')
    def onchange_tipo_contrato(self):
        if self.sTipoContrato == 'indefinido':
            self.dFechaFin = False
        elif self.sTipoContrato in ('temporal', 'obra') and self.dFechaInicio and not self.dFechaFin:
            self.dFechaFin = self.dFechaInicio + timedelta(days=90)

    @api.onchange('fPrecioHora')
    def onchange_precio_hora(self):
        if self.fPrecioHora and self.fPrecioHora < 0:
            self.fPrecioHora = abs(self.fPrecioHora)
            return {
                'warning': {'title': 'Precio negativo', 'message': 'El precio por hora se guarda siempre en positivo.'}
            }

    # Reglas de negocio (capa ORM)
    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'fPrecioHora' in fields_list and not res.get('fPrecioHora') and res.get('empleado_id'):
            # Se propone el precio del último contrato del MISMO empleado
            ultimo = self.search([('empleado_id', '=', res['empleado_id']), ('fPrecioHora', '>', 0)],
                                 order='dFechaInicio desc', limit=1)
            res['fPrecioHora'] = ultimo.fPrecioHora or 0.0
        return res

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('sTipoContrato') == 'indefinido':
                vals['dFechaFin'] = False
            if vals.get('fPrecioHora'):
                vals['fPrecioHora'] = round(vals['fPrecioHora'], 2)
        return super().create(vals_list)

    def write(self, vals):
        if 'dFechaInicio' in vals or 'empleado_id' in vals:
            for record in self:
                if record.despido_ids:
                    raise models.UserError('No se puede cambiar el inicio ni el empleado de un contrato que tiene despido.')
        if vals.get('fPrecioHora'):
            vals['fPrecioHora'] = round(vals['fPrecioHora'], 2)
        return super().write(vals)

    def unlink(self):
        for record in self:
            if record.despido_ids:
                raise models.UserError('No se puede eliminar el contrato de %s: tiene un despido registrado.' % record.empleado_id.sNombre)
        return super().unlink()

    def copy_data(self, default=None):
        # La copia es la renovación: empieza al día siguiente del fin y dura lo mismo que el original
        default = dict(default or {})
        vals_list = super().copy_data(default=default)
        hoy = fields.Date.context_today(self)
        for record, vals in zip(self, vals_list):
            if 'dFechaInicio' not in default:
                vals['dFechaInicio'] = (record.dFechaFin or hoy) + timedelta(days=1)
            if 'dFechaFin' not in default:
                duracion = record.dFechaFin - record.dFechaInicio if record.dFechaFin else None
                vals['dFechaFin'] = vals['dFechaInicio'] + duracion if duracion is not None else False
        return vals_list

    def action_registrar_despido(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Registrar despido',
            'res_model': 'upoferia.rrhh.despido',
            'view_mode': 'form',
            'context': {'default_contrato_laboral_id': self.id},
            'target': 'new',
        }