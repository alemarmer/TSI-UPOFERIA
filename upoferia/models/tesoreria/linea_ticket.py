from odoo import models, fields, api

CANTIDAD_MAXIMA = 99


class LineaTicket(models.Model):

    _name = 'upoferia.linea_ticket'
    _description = 'Línea de ticket'
    _order = 'ticket_id, iNumeroLinea'

    iNumeroLinea = fields.Integer(string="Nº de línea", required=True, help="Identifica la línea dentro de su ticket")
    iCantidad = fields.Integer(string="Cantidad", required=True, default=1)
    fPrecioUnitario = fields.Float(string="Precio unitario", required=True, digits=(10, 2))
    # Campos calculados
    fSubtotal = fields.Float(string="Subtotal", digits=(10, 2), compute='_compute_subtotal', store=True)
    iXp = fields.Integer(string="XP", compute='_compute_subtotal', store=True,
                         help="Experiencia que da la línea: XP del producto por la cantidad")
    selEstadoTicket = fields.Selection(related='ticket_id.selEstado', string="Estado del ticket")

    # Relaciones
    ticket_id = fields.Many2one('upoferia.ticket', string="Ticket", required=True, ondelete='cascade')
    producto_id = fields.Many2one('upoferia.producto', string="Producto", required=True)
    # Relaciones con modelos de otro grupo
    registro_xp_id = fields.Many2one('upoferia.gamificacion.registro_xp', string="Registro de XP")  # REGISTRO_XP (nombre_temporada_pase, dni_socio)

    _sql_constraints = [
        ('numero_linea_ticket_unique', 'UNIQUE("ticket_id", "iNumeroLinea")',
         'Ya existe una línea con ese número en este ticket.'),
    ]

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    @api.constrains('iNumeroLinea')
    def _check_numero_linea(self):
        for record in self:
            if record.iNumeroLinea <= 0:
                raise models.ValidationError('El número de línea debe ser mayor que 0.')

    @api.constrains('iCantidad')
    def _check_cantidad(self):
        for record in self:
            if not (0 < record.iCantidad <= CANTIDAD_MAXIMA):
                raise models.ValidationError('La cantidad debe estar entre 1 y %s.' % CANTIDAD_MAXIMA)

    @api.constrains('fPrecioUnitario')
    def _check_precio_unitario(self):
        for record in self:
            if record.fPrecioUnitario < 0:
                raise models.ValidationError('El precio unitario no puede ser negativo.')

    @api.constrains('producto_id')
    def _check_producto_a_la_venta(self):
        for record in self:
            if not record.producto_id.bActivo:
                raise models.ValidationError('El producto «%s» está retirado de la venta.' % record.producto_id.sNombre)

    @api.constrains('producto_id', 'ticket_id')
    def _check_producto_repetido(self):
        for record in self:
            if self.search_count([('ticket_id', '=', record.ticket_id.id), ('producto_id', '=', record.producto_id.id),
                                  ('id', '!=', record.id)]):
                raise models.ValidationError('«%s» ya está en el ticket: aumenta la cantidad de esa línea.'
                                      % record.producto_id.sNombre)

    @api.constrains('ticket_id', 'iCantidad', 'fPrecioUnitario', 'producto_id')
    def _check_ticket_abierto(self):
        for record in self:
            if record.ticket_id.selEstado != 'abierto':
                raise models.ValidationError('El ticket %s ya está cerrado: no se pueden cambiar sus líneas.'
                                      % record.ticket_id.sReferencia)

    # ------------------------------------------------------------------
    # Reglas de negocio
    # ------------------------------------------------------------------
    @api.depends('iCantidad', 'fPrecioUnitario', 'producto_id.iXpOtorgada')
    def _compute_subtotal(self):
        for record in self:
            record.fSubtotal = record.iCantidad * record.fPrecioUnitario
            record.iXp = record.iCantidad * record.producto_id.iXpOtorgada

    @api.model_create_multi
    def create(self, vals_list):
        ultimo_numero = {}
        for vals in vals_list:
            ticket = self.env['upoferia.ticket'].browse(vals.get('ticket_id'))
            # Número de línea consecutivo dentro del ticket (también si se crean varias a la vez)
            if ticket and ticket.id not in ultimo_numero:
                ultimo_numero[ticket.id] = max(ticket.linea_ids.mapped('iNumeroLinea') or [0])
            if not vals.get('iNumeroLinea') and ticket:
                ultimo_numero[ticket.id] += 1
                vals['iNumeroLinea'] = ultimo_numero[ticket.id]
            elif ticket:
                ultimo_numero[ticket.id] = max(ultimo_numero[ticket.id], vals['iNumeroLinea'])
            # Precio según la tarifa del ticket
            if 'fPrecioUnitario' not in vals and vals.get('producto_id') and ticket.tarifa_id:
                producto = self.env['upoferia.producto'].browse(vals['producto_id'])
                vals['fPrecioUnitario'] = ticket.tarifa_id.precio_de(producto)
        return super().create(vals_list)

    def unlink(self):
        if self.filtered(lambda l: l.ticket_id.selEstado != 'abierto'):
            raise models.ValidationError('No se pueden borrar líneas de un ticket cerrado.')
        return super().unlink()

    @api.onchange('producto_id')
    def onchange_producto(self):
        if self.producto_id and self.ticket_id.tarifa_id:
            self.update({'fPrecioUnitario': self.ticket_id.tarifa_id.precio_de(self.producto_id)})
        elif self.producto_id:
            self.update({'fPrecioUnitario': self.producto_id.fPrecioSocio})

    @api.onchange('iCantidad')
    def onchange_cantidad(self):
        if self.iCantidad < 1:
            self.update({'iCantidad': 1})
            return {
                'warning': {
                    'title': 'Cantidad incorrecta',
                    'message': 'La cantidad mínima es 1.'
                }
            }
        if self.iCantidad > 50:
            return {
                'warning': {
                    'title': 'Cantidad elevada',
                    'message': 'Se van a cobrar %s unidades en una sola línea. Comprueba que es correcto.' % self.iCantidad
                }
            }

    @api.onchange('fPrecioUnitario')
    def onchange_precio_unitario(self):
        if self.fPrecioUnitario < 0:
            self.update({'fPrecioUnitario': abs(self.fPrecioUnitario)})
        if self.fPrecioUnitario == 0:
            return {
                'warning': {
                    'title': 'Precio a cero',
                    'message': 'La línea tiene precio 0 €. Si es una invitación es correcto; si no, revisa el precio.'
                }
            }
