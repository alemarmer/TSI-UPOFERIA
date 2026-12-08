from odoo import models, fields, api
import re


class Tarifa(models.Model):

    _name = 'upoferia.tarifa'
    _description = 'Tarifa de precios'
    _rec_name = 'sNombre'
    _order = 'fPorcentajeAjuste'

    sNombre = fields.Char(string="Nombre", required=True, help="Identificador único de la tarifa")
    sMoneda = fields.Char(string="Moneda", size=3, default='EUR', help="Código ISO de la moneda (EUR, USD…)")
    fPorcentajeAjuste = fields.Float(string="Ajuste sobre precio socio (%)", digits=(5, 2), default=0.0,
                                     help="0 = precio de socio; 20 = un 20 % más caro (público); -10 = un 10 % más barato")
    bActiva = fields.Boolean(string="Activa", default=True)
    # Campos calculados
    iNumTickets = fields.Integer(string="Nº de tickets", compute='_compute_resumen', store=True)
    fTotalVendido = fields.Float(string="Total vendido", digits=(10, 2), compute='_compute_resumen', store=True)

    # Relaciones
    ticket_ids = fields.One2many('upoferia.ticket', 'tarifa_id', string="Tickets")

    _sql_constraints = [
        ('nombre_unique', 'UNIQUE("sNombre")', 'Ya existe una tarifa con ese nombre.'),
    ]

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    @api.constrains('sNombre')
    def _check_nombre(self):
        for record in self:
            if not record.sNombre.strip():
                raise models.ValidationError('El nombre de la tarifa no puede estar vacío.')

    @api.constrains('sNombre')
    def _check_nombre_repetido(self):
        for record in self:
            if self.search_count([('id', '!=', record.id), ('sNombre', '=ilike', record.sNombre.strip())]):
                raise models.ValidationError('Ya existe una tarifa «%s» (sin distinguir mayúsculas).' % record.sNombre)

    @api.constrains('sMoneda')
    def _check_moneda(self):
        for record in self:
            if record.sMoneda and not re.fullmatch(r'[A-Z]{3}', record.sMoneda):
                raise models.ValidationError('La moneda «%s» no es un código ISO válido: deben ser 3 letras, por ejemplo EUR.'
                                      % record.sMoneda)

    @api.constrains('fPorcentajeAjuste')
    def _check_porcentaje_ajuste(self):
        for record in self:
            if not (-100 < record.fPorcentajeAjuste <= 200):
                raise models.ValidationError('El ajuste de la tarifa debe estar entre -100 % (sin llegar) y +200 %.')

    @api.constrains('bActiva')
    def _check_ultima_activa(self):
        for record in self.filtered(lambda r: not r.bActiva):
            if not self.search_count([('bActiva', '=', True)]):
                raise models.ValidationError('Debe quedar al menos una tarifa activa para poder hacer tickets.')

    # ------------------------------------------------------------------
    # Reglas de negocio
    # ------------------------------------------------------------------
    @api.depends('ticket_ids.fTotal')
    def _compute_resumen(self):
        for record in self:
            record.iNumTickets = len(record.ticket_ids)
            record.fTotalVendido = sum(record.ticket_ids.mapped('fTotal'))

    def precio_de(self, producto):
        """Precio de un producto aplicando el ajuste de esta tarifa."""
        self.ensure_one()
        return round(producto.fPrecioSocio * (1 + self.fPorcentajeAjuste / 100), 2)

    def write(self, vals):
        if 'fPorcentajeAjuste' in vals and self.mapped('ticket_ids').filtered(lambda t: t.selEstado != 'abierto'):
            raise models.ValidationError('No se puede cambiar el ajuste de una tarifa con tickets ya cobrados: '
                                  'crea una tarifa nueva.')
        return super().write(vals)

    def unlink(self):
        if self.mapped('ticket_ids'):
            raise models.ValidationError('No se pueden borrar tarifas con tickets; desactívalas.')
        return super().unlink()

    def btn_activar(self):
        for record in self:
            record.update({'bActiva': True})

    def btn_desactivar(self):
        for record in self:
            record.update({'bActiva': False})

    @api.onchange('sNombre')
    def onchange_nombre(self):
        if self.sNombre:
            nombre = ' '.join(self.sNombre.split())
            self.update({'sNombre': nombre[:1].upper() + nombre[1:]})

    @api.onchange('sMoneda')
    def onchange_moneda(self):
        if self.sMoneda:
            self.update({'sMoneda': self.sMoneda.strip().upper()})
            if self.sMoneda != 'EUR':
                return {
                    'warning': {
                        'title': 'Moneda distinta del euro',
                        'message': 'La tarifa usará %s en lugar de EUR. Comprueba que es correcto.' % self.sMoneda
                    }
                }

    @api.onchange('fPorcentajeAjuste')
    def onchange_porcentaje_ajuste(self):
        if self.fPorcentajeAjuste <= -100:
            self.update({'fPorcentajeAjuste': 0.0})
            return {
                'warning': {
                    'title': 'Ajuste incorrecto',
                    'message': 'Un descuento del 100 % o más dejaría los productos gratis; se ha puesto a 0.'
                }
            }
