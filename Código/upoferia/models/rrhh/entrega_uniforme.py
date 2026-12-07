# Autor: Juanjo (Personal - RRHH y Turnos)
from odoo import models, fields, api
import re

TALLAS = ('XS', 'S', 'M', 'L', 'XL', 'XXL', 'XXXL')


class EntregaUniforme(models.Model):

    _name = 'upoferia.rrhh.entrega_uniforme'
    _description = 'Entrega de uniforme a un empleado'
    _rec_names_search = ['empleado_id', 'sPrenda']
    _order = 'dFechaEntrega desc'

    dFechaEntrega = fields.Date(string="Fecha de entrega", required=True, default=fields.Date.context_today)
    sPrenda = fields.Char(string="Prenda", size=100, required=True)
    sTalla = fields.Char(string="Talla", size=10, help="XS, S, M, L, XL, XXL o numérica (34-60)")
    iCantidad = fields.Integer(string="Cantidad", default=1)
    sEstado = fields.Selection([('entregado', 'Entregado'),
                               ('devuelto', 'Devuelto'),
                               ('perdido', 'Perdido'),
                               ('deteriorado', 'Deteriorado'),],
                              'Estado', default='entregado')
    dFechaDevolucion = fields.Date(string="Fecha de devolución")

    # Relaciones
    empleado_id = fields.Many2one('upoferia.rrhh.empleado', string="Empleado", required=True, ondelete='cascade')

    _sql_constraints = [
        ('natural_unique', 'UNIQUE(empleado_id, "dFechaEntrega", "sPrenda")', 'Ese empleado ya recibió esa prenda en esa fecha.'),
        ('cantidad_check', 'CHECK("iCantidad" > 0)', 'La cantidad debe ser mayor que 0 (RN-68).'),
        ('fechas_check', 'CHECK("dFechaDevolucion" IS NULL OR "dFechaDevolucion" >= "dFechaEntrega")',
         'La fecha de devolución no puede ser anterior a la de entrega (RN-68).'),
    ]

    @api.depends('empleado_id.sNombre', 'sPrenda', 'dFechaEntrega')
    def _compute_display_name(self):
        for record in self:
            record.display_name = '%s – %s (%s)' % (record.empleado_id.sNombre or '?', record.sPrenda or '?', record.dFechaEntrega or '')

    # Validaciones
    @api.constrains('sPrenda')
    def _check_prenda(self):
        for record in self:
            if not record.sPrenda.strip():
                raise models.ValidationError('La prenda no puede estar vacía.')

    @api.constrains('sTalla')
    def _check_talla(self):
        for record in self:
            if record.sTalla:
                t = record.sTalla.strip().upper()
                if t not in TALLAS and not (re.fullmatch(r'\d{2}', t) and 34 <= int(t) <= 60):
                    raise models.ValidationError('La talla «%s» no es válida. Usa XS, S, M, L, XL, XXL, XXXL o un número entre 34 y 60.'
                                          % record.sTalla)

    @api.constrains('sEstado', 'dFechaDevolucion')
    def _check_estado_devolucion(self):
        for record in self:
            if record.sEstado == 'devuelto' and not record.dFechaDevolucion:
                raise models.ValidationError('Una entrega «Devuelta» debe indicar la fecha de devolución.')
            if record.sEstado == 'entregado' and record.dFechaDevolucion:
                raise models.ValidationError('Una entrega con fecha de devolución no puede seguir en estado «Entregado».')

    @api.constrains('dFechaEntrega')
    def _check_fecha_entrega(self):
        hoy = fields.Date.context_today(self)
        for record in self:
            if record.dFechaEntrega > hoy:
                raise models.ValidationError('La fecha de entrega no puede ser futura.')

    @api.constrains('iCantidad')
    def _check_cantidad_maxima(self):
        for record in self:
            if record.iCantidad > 10:
                raise models.ValidationError('No se pueden entregar más de 10 unidades de una prenda a la vez.')

    @api.onchange('dFechaDevolucion')
    def onchange_fecha_devolucion(self):
        if self.dFechaDevolucion and self.sEstado == 'entregado':
            self.sEstado = 'devuelto'

    @api.onchange('sEstado')
    def onchange_estado(self):
        if self.sEstado == 'devuelto' and not self.dFechaDevolucion:
            self.dFechaDevolucion = fields.Date.context_today(self)
        elif self.sEstado == 'entregado':
            self.dFechaDevolucion = False

    @api.onchange('iCantidad')
    def onchange_cantidad(self):
        if self.iCantidad is not False and self.iCantidad < 1:
            self.iCantidad = 1
            return {
                'warning': {'title': 'Cantidad incorrecta', 'message': 'La cantidad mínima es 1.'}
            }

    # Reglas de negocio (capa ORM)
    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'sEstado' in fields_list:
            res['sEstado'] = 'entregado'
        return res

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('sTalla'):
                vals['sTalla'] = vals['sTalla'].strip().upper()
            if vals.get('sPrenda'):
                vals['sPrenda'] = vals['sPrenda'].strip().capitalize()
            if vals.get('dFechaDevolucion') and vals.get('sEstado', 'entregado') == 'entregado':
                vals['sEstado'] = 'devuelto'
        return super().create(vals_list)

    def write(self, vals):
        if vals.get('sTalla'):
            vals['sTalla'] = vals['sTalla'].strip().upper()
        if vals.get('sPrenda'):
            vals['sPrenda'] = vals['sPrenda'].strip().capitalize()
        if vals.get('dFechaDevolucion') and 'sEstado' not in vals:
            # Solo pasa a «Devuelto» lo que estaba entregado (no lo perdido o deteriorado)
            entregadas = self.filtered(lambda r: r.sEstado == 'entregado')
            if entregadas:
                super(EntregaUniforme, entregadas).write(dict(vals, sEstado='devuelto'))
            return super(EntregaUniforme, self - entregadas).write(vals)
        return super().write(vals)

    def unlink(self):
        for record in self:
            if record.sEstado == 'entregado':
                raise models.UserError('No se puede eliminar una entrega pendiente de devolución (%s).' % record.display_name)
        return super().unlink()

    def copy(self, default=None):
        default = dict(default or {})
        default.update({'dFechaEntrega': fields.Date.context_today(self), 'sEstado': 'entregado', 'dFechaDevolucion': False})
        return super().copy(default)

    def action_registrar_devolucion(self):
        hoy = fields.Date.context_today(self)
        for record in self:
            record.write({'sEstado': 'devuelto', 'dFechaDevolucion': max(hoy, record.dFechaEntrega)})