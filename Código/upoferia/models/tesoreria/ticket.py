from odoo import models, fields, api


class Ticket(models.Model):

    _name = 'upoferia.ticket'
    _description = 'Ticket de consumición'
    _rec_name = 'sReferencia'
    _order = 'dtFecha desc'

    sReferencia = fields.Char(string="Referencia", required=True, help="Identificador único del ticket",
                              default=lambda self: self._default_referencia())
    dtFecha = fields.Datetime(string="Fecha", required=True, default=fields.Datetime.now)
    selEstado = fields.Selection([('abierto', 'Abierto'),
                                  ('cobrado', 'Cobrado'),
                                  ('anulado', 'Anulado'),],
                                 'Estado', default='abierto')
    # Campos calculados
    fTotal = fields.Float(string="Total", digits=(10, 2), compute='_compute_totales', store=True)
    iNumLineas = fields.Integer(string="Nº de líneas", compute='_compute_totales', store=True)
    iNumUnidades = fields.Integer(string="Unidades", compute='_compute_totales', store=True)
    iXpTotal = fields.Integer(string="XP total", compute='_compute_totales', store=True)
    bCobrado = fields.Boolean(string="Cobrado en tesorería", compute='_compute_cobrado', store=True,
                              help="Tiene un movimiento confirmado que lo cobra")

    # Relaciones
    tarifa_id = fields.Many2one('upoferia.tarifa', string="Tarifa", required=True)
    linea_ids = fields.One2many('upoferia.linea_ticket', 'ticket_id', string="Líneas del ticket")
    movimiento_ids = fields.One2many('upoferia.movimiento', 'ticket_id', string="Movimiento")

    _sql_constraints = [
        ('referencia_unique', 'UNIQUE("sReferencia")', 'Ya existe un ticket con esa referencia.'),
    ]

    def _default_referencia(self):
        """Siguiente referencia libre del año: TCK-AAAA-NNNN."""
        anio = fields.Date.context_today(self).year
        numero = self.search_count([('sReferencia', 'like', 'TCK-%s-' % anio)]) + 1
        while self.search_count([('sReferencia', '=', 'TCK-%s-%04d' % (anio, numero))]):
            numero += 1
        return 'TCK-%s-%04d' % (anio, numero)

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    @api.constrains('sReferencia')
    def _check_referencia(self):
        for record in self:
            if not record.sReferencia.strip():
                raise models.ValidationError('La referencia del ticket no puede estar vacía.')

    @api.constrains('dtFecha')
    def _check_fecha(self):
        ahora = fields.Datetime.now()
        for record in self:
            if record.dtFecha > ahora:
                raise models.ValidationError('Un ticket no puede tener fecha futura (%s).' % record.dtFecha)

    @api.constrains('tarifa_id')
    def _check_tarifa_activa(self):
        for record in self:
            if record.selEstado == 'abierto' and not record.tarifa_id.bActiva:
                raise models.ValidationError('La tarifa «%s» está desactivada.' % record.tarifa_id.sNombre)

    @api.constrains('selEstado')
    def _check_cobrado_con_lineas(self):
        for record in self:
            if record.selEstado == 'cobrado' and (not record.linea_ids or record.fTotal <= 0):
                raise models.ValidationError('No se puede cobrar el ticket %s: no tiene líneas o su total es 0 €.'
                                      % record.sReferencia)

    @api.constrains('selEstado')
    def _check_anular_cobrado(self):
        for record in self:
            if record.selEstado == 'anulado' and record.bCobrado:
                raise models.ValidationError('El ticket %s ya se ha cobrado en tesorería: anula antes su movimiento.'
                                      % record.sReferencia)

    # ------------------------------------------------------------------
    # Reglas de negocio
    # ------------------------------------------------------------------
    @api.depends('linea_ids.fSubtotal', 'linea_ids.iCantidad', 'linea_ids.iXp')
    def _compute_totales(self):
        for record in self:
            record.fTotal = sum(record.linea_ids.mapped('fSubtotal'))
            record.iNumLineas = len(record.linea_ids)
            record.iNumUnidades = sum(record.linea_ids.mapped('iCantidad'))
            record.iXpTotal = sum(record.linea_ids.mapped('iXp'))

    @api.depends('movimiento_ids.selEstado')
    def _compute_cobrado(self):
        for record in self:
            record.bCobrado = bool(record.movimiento_ids.filtered(lambda m: m.selEstado == 'confirmado'))

    def btn_cobrar(self):
        """Cierra el ticket y abre el movimiento de tesorería que lo cobra, ya relleno."""
        self.ensure_one()
        if self.selEstado != 'abierto':
            raise models.ValidationError('Solo se pueden cobrar tickets abiertos.')
        self.update({'selEstado': 'cobrado'})
        movimiento = self.env['upoferia.movimiento'].search([('ticket_id', '=', self.id),
                                                             ('selEstado', '!=', 'anulado')], limit=1)
        if not movimiento:
            metodo = self.env['upoferia.metodo_pago'].search([('bActivo', '=', True)], limit=1)
            caja = self.env['upoferia.caja'].search([('bActiva', '=', True)], limit=1)
            if not metodo or not caja:
                raise models.ValidationError('Para cobrar hace falta al menos un método de pago y una caja activos.')
            movimiento = self.env['upoferia.movimiento'].create({
                'selTipo': 'consumo_barra',
                'ticket_id': self.id,
                'fImporte': self.fTotal,
                'sConcepto': 'Cobro del ticket %s' % self.sReferencia,
                'metodo_pago_id': metodo.id,
                'caja_id': caja.id,
            })
        return {
            'type': 'ir.actions.act_window',
            'name': 'Cobro del ticket',
            'res_model': 'upoferia.movimiento',
            'res_id': movimiento.id,
            'view_mode': 'form',
            'target': 'current',
        }

    def btn_anular(self):
        for record in self:
            record.update({'selEstado': 'anulado'})
            record.movimiento_ids.filtered(lambda m: m.selEstado == 'borrador').write({'selEstado': 'anulado'})

    def btn_reabrir(self):
        for record in self:
            if record.bCobrado:
                raise models.ValidationError('El ticket %s ya está cobrado en tesorería.' % record.sReferencia)
            record.update({'selEstado': 'abierto'})

    def btn_aplicar_tarifa(self):
        """Recalcula el precio de todas las líneas con la tarifa actual del ticket."""
        for record in self:
            if record.selEstado != 'abierto':
                raise models.ValidationError('Solo se puede cambiar la tarifa de un ticket abierto.')
            for linea in record.linea_ids:
                linea.update({'fPrecioUnitario': record.tarifa_id.precio_de(linea.producto_id)})

    def write(self, vals):
        cambios = set(vals) - {'selEstado'}
        if cambios and self.filtered(lambda t: t.selEstado != 'abierto'):
            raise models.ValidationError('Un ticket cobrado o anulado no se puede modificar; reábrelo si hace falta.')
        return super().write(vals)

    def unlink(self):
        if self.mapped('movimiento_ids') or self.filtered(lambda t: t.selEstado == 'cobrado'):
            raise models.ValidationError('No se pueden borrar tickets cobrados o con movimientos; anúlalos.')
        return super().unlink()

    @api.onchange('dtFecha')
    def onchange_fecha(self):
        if self.dtFecha and self.dtFecha > fields.Datetime.now():
            self.update({'dtFecha': fields.Datetime.now()})
            return {
                'warning': {
                    'title': 'Fecha futura',
                    'message': 'Un ticket se registra en el momento de la venta; se ha puesto la fecha y hora actuales.'
                }
            }

    @api.onchange('tarifa_id')
    def onchange_tarifa(self):
        if self.tarifa_id and self.linea_ids:
            for linea in self.linea_ids:
                linea.update({'fPrecioUnitario': self.tarifa_id.precio_de(linea.producto_id)})
