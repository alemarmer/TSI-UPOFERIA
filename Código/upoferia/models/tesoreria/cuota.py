from odoo import models, fields, api
from datetime import timedelta

# Plazo máximo entre emisión y vencimiento según la periodicidad
PLAZO_MAXIMO_DIAS = {'mensual': 31, 'anual': 366, 'unica': 366}
# Plazo que se propone al rellenar la fecha de emisión
PLAZO_PROPUESTO_DIAS = {'mensual': 15, 'anual': 30, 'unica': 30}
CAMPOS_BLOQUEADOS_CON_PAGOS = {'tipo_cuota_id', 'bonificacion_id', 'socio_id', 'fImporteBase'}


class Cuota(models.Model):
    _name = 'upoferia.cuota'
    _description = 'Cuota de socio'
    _rec_name = 'sReferencia'
    _order = 'iEjercicio desc, sReferencia'

    sReferencia = fields.Char(string="Referencia", required=True, help="Identificador único de la cuota",
                              default=lambda self: self._default_referencia())
    iEjercicio = fields.Integer(string="Ejercicio", required=True,
                                default=lambda self: fields.Date.context_today(self).year)
    dFechaEmision = fields.Date(string="Fecha de emisión", required=True, default=fields.Date.context_today)
    dFechaVencimiento = fields.Date(string="Fecha de vencimiento", required=True)
    selPeriodicidad = fields.Selection([('anual', 'Anual'),
                                     ('mensual', 'Mensual'),
                                     ('unica', 'Única'),],
                                    'Periodicidad', default='anual')
    fImporteBase = fields.Float(string="Importe base", digits=(10, 2),
                                help="Importe del tipo de cuota en el momento de emitirla")
    # Campos calculados
    fDescuento = fields.Float(string="Descuento", digits=(10, 2), compute='_compute_importes', store=True)
    fImporteFinal = fields.Float(string="Importe final", digits=(10, 2), compute='_compute_importes', store=True)
    fImportePagado = fields.Float(string="Pagado", digits=(10, 2), compute='_compute_pagos', store=True)
    fImportePendiente = fields.Float(string="Pendiente", digits=(10, 2), compute='_compute_pagos', store=True)
    selEstadoPago = fields.Selection([('pendiente', 'Pendiente'),
                                      ('parcial', 'Pagada en parte'),
                                      ('pagada', 'Pagada'),
                                      ('vencida', 'Vencida'),],
                                     string="Estado del pago", compute='_compute_estado_pago')
    # Relaciones
    tipo_cuota_id = fields.Many2one('upoferia.tipo_cuota', string="Tipo de cuota", required=True)
    bonificacion_id = fields.Many2one('upoferia.bonificacion', string="Bonificación")
    movimiento_ids = fields.One2many('upoferia.movimiento', 'cuota_id', string="Movimientos")
    # Relaciones con modelos de otro grupo
    socio_id = fields.Many2one('upoferia.socios.socio', string="Socio", required=True)  # SOCIO (dni_socio)

    _sql_constraints = [
        ('referencia_unique', 'UNIQUE("sReferencia")', 'Ya existe una cuota con esa referencia.'),
    ]

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    @api.constrains('sReferencia')
    def _check_referencia(self):
        for record in self:
            if not record.sReferencia.strip():
                raise models.ValidationError('La referencia de la cuota no puede estar vacía.')

    @api.constrains('iEjercicio')
    def _check_ejercicio(self):
        for record in self:
            if not (2000 <= record.iEjercicio <= 2100):
                raise models.ValidationError('El ejercicio debe ser un año válido (2000-2100).')

    @api.constrains('iEjercicio', 'dFechaEmision')
    def _check_emision_ejercicio(self):
        for record in self:
            if abs(record.dFechaEmision.year - record.iEjercicio) > 1:
                raise models.ValidationError('La fecha de emisión (%s) no corresponde al ejercicio %s.'
                                      % (record.dFechaEmision, record.iEjercicio))

    @api.constrains('dFechaEmision', 'dFechaVencimiento', 'selPeriodicidad')
    def _check_fechas(self):
        for record in self:
            if record.dFechaVencimiento < record.dFechaEmision:
                raise models.ValidationError('La fecha de vencimiento no puede ser anterior a la de emisión.')
            plazo = PLAZO_MAXIMO_DIAS.get(record.selPeriodicidad, 366)
            if (record.dFechaVencimiento - record.dFechaEmision).days > plazo:
                raise models.ValidationError('Una cuota %s debe vencer como mucho %s días después de emitirse.'
                                      % (dict(self._fields['selPeriodicidad'].selection).get(record.selPeriodicidad),
                                         plazo))

    @api.constrains('socio_id', 'tipo_cuota_id', 'iEjercicio', 'selPeriodicidad')
    def _check_duplicada(self):
        for record in self.filtered(lambda r: r.selPeriodicidad != 'mensual'):
            if self.search_count([('id', '!=', record.id),
                                  ('socio_id', '=', record.socio_id.id),
                                  ('tipo_cuota_id', '=', record.tipo_cuota_id.id),
                                  ('iEjercicio', '=', record.iEjercicio),
                                  ('selPeriodicidad', '!=', 'mensual')]):
                raise models.ValidationError('Este socio ya tiene una cuota «%s» en el ejercicio %s.'
                                      % (record.tipo_cuota_id.sNombre, record.iEjercicio))

    @api.constrains('tipo_cuota_id', 'bonificacion_id')
    def _check_catalogos_activos(self):
        for record in self:
            if not record.tipo_cuota_id.bActivo:
                raise models.ValidationError('El tipo de cuota «%s» está desactivado.' % record.tipo_cuota_id.sNombre)
            if record.bonificacion_id and not record.bonificacion_id.bActiva:
                raise models.ValidationError('La bonificación «%s» está desactivada.' % record.bonificacion_id.sNombre)

    # ------------------------------------------------------------------
    # Reglas de negocio
    # ------------------------------------------------------------------
    def _default_referencia(self):
        """Propone la siguiente referencia libre del año: CUO-2026-001, CUO-2026-002..."""
        anio = fields.Date.context_today(self).year
        numero = self.search_count([('sReferencia', '=like', 'CUO-%s-%%' % anio)]) + 1
        while self.search_count([('sReferencia', '=', 'CUO-%s-%03d' % (anio, numero))]):
            numero += 1
        return 'CUO-%s-%03d' % (anio, numero)

    @api.depends('fImporteBase', 'bonificacion_id.fPorcentajeDescuento')
    def _compute_importes(self):
        for record in self:
            record.fDescuento = round(record.fImporteBase * record.bonificacion_id.fPorcentajeDescuento / 100, 2)
            record.fImporteFinal = record.fImporteBase - record.fDescuento

    @api.depends('fImporteFinal', 'movimiento_ids.selEstado', 'movimiento_ids.fImporte')
    def _compute_pagos(self):
        for record in self:
            confirmados = record.movimiento_ids.filtered(lambda m: m.selEstado == 'confirmado')
            record.fImportePagado = sum(confirmados.mapped('fImporte'))
            record.fImportePendiente = max(record.fImporteFinal - record.fImportePagado, 0.0)

    @api.depends('fImportePagado', 'fImportePendiente', 'dFechaVencimiento')
    def _compute_estado_pago(self):
        hoy = fields.Date.context_today(self)
        for record in self:
            if record.fImportePendiente <= 0.005:
                record.selEstadoPago = 'pagada'
            elif record.dFechaVencimiento and record.dFechaVencimiento < hoy:
                record.selEstadoPago = 'vencida'
            elif record.fImportePagado > 0:
                record.selEstadoPago = 'parcial'
            else:
                record.selEstadoPago = 'pendiente'

    @api.model_create_multi
    def create(self, vals_list):
        # El importe base se copia del tipo de cuota al emitirla: si el tipo cambia luego de precio,
        # las cuotas ya emitidas no cambian.
        for vals in vals_list:
            if vals.get('tipo_cuota_id') and not vals.get('fImporteBase'):
                vals['fImporteBase'] = self.env['upoferia.tipo_cuota'].browse(vals['tipo_cuota_id']).fImporte
        return super().create(vals_list)

    def write(self, vals):
        for record in self:
            if record.fImportePagado > 0 and set(vals) & CAMPOS_BLOQUEADOS_CON_PAGOS:
                raise models.ValidationError('La cuota %s ya tiene pagos: no se puede cambiar el socio, el tipo, '
                                      'la bonificación ni el importe.' % record.sReferencia)
        if vals.get('tipo_cuota_id') and 'fImporteBase' not in vals:
            vals['fImporteBase'] = self.env['upoferia.tipo_cuota'].browse(vals['tipo_cuota_id']).fImporte
        return super().write(vals)

    @api.model
    def _corregir_importes_base(self):
        """Se ejecuta al instalar o actualizar el módulo (data/tesoreria/actualizar_datos.xml): las cuotas
        creadas antes de existir fImporteBase lo tienen a 0; se les copia el importe de su tipo de cuota."""
        sin_importe = self.search([('fImporteBase', '=', 0), ('tipo_cuota_id', '!=', False)])
        for cuota in sin_importe.filtered(lambda c: c.fImportePagado == 0):
            cuota.write({'fImporteBase': cuota.tipo_cuota_id.fImporte})

    def unlink(self):
        if self.filtered(lambda r: r.fImportePagado > 0):
            raise models.ValidationError('No se pueden borrar cuotas que ya tienen pagos confirmados.')
        return super().unlink()

    def btn_registrar_pago(self):
        """Crea el movimiento de cobro por lo que falta por pagar y lo abre."""
        self.ensure_one()
        if self.fImportePendiente <= 0.005:
            raise models.ValidationError('La cuota %s ya está pagada.' % self.sReferencia)
        metodo = self.env['upoferia.metodo_pago'].search([('bActivo', '=', True)], limit=1)
        if not metodo:
            raise models.ValidationError('No hay ningún método de pago activo.')
        movimiento = self.env['upoferia.movimiento'].create({
            'selTipo': 'cuota_socio',
            'fImporte': self.fImportePendiente,
            'cuota_id': self.id,
            'socio_id': self.socio_id.id,
            'metodo_pago_id': metodo.id,
            'sConcepto': 'Pago de la cuota %s' % self.sReferencia,
        })
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'upoferia.movimiento',
            'res_id': movimiento.id,
            'view_mode': 'form',
            'target': 'current',
        }

    def btn_renovar(self):
        """Emite la cuota del ejercicio siguiente para el mismo socio, tipo y bonificación."""
        for record in self:
            siguiente = record.iEjercicio + 1
            if self.search_count([('socio_id', '=', record.socio_id.id),
                                  ('tipo_cuota_id', '=', record.tipo_cuota_id.id),
                                  ('iEjercicio', '=', siguiente)]):
                raise models.ValidationError('El socio ya tiene la cuota del ejercicio %s.' % siguiente)
            emision = record.dFechaEmision.replace(year=record.dFechaEmision.year + 1)
            self.create({
                'iEjercicio': siguiente,
                'dFechaEmision': emision,
                'dFechaVencimiento': emision + (record.dFechaVencimiento - record.dFechaEmision),
                'selPeriodicidad': record.selPeriodicidad,
                'tipo_cuota_id': record.tipo_cuota_id.id,
                'bonificacion_id': record.bonificacion_id.id,
                'socio_id': record.socio_id.id,
            })

    def btn_actualizar_importe(self):
        """Vuelve a copiar el precio actual del tipo de cuota (solo si aún no hay pagos)."""
        for record in self:
            record.update({'fImporteBase': record.tipo_cuota_id.fImporte})

    @api.onchange('dFechaEmision', 'selPeriodicidad')
    def onchange_fecha_emision(self):
        if self.dFechaEmision:
            self.update({
                'iEjercicio': self.dFechaEmision.year,
                'dFechaVencimiento': self.dFechaEmision + timedelta(days=PLAZO_PROPUESTO_DIAS.get(self.selPeriodicidad, 30)),
            })

    @api.onchange('dFechaVencimiento')
    def onchange_fecha_vencimiento(self):
        if self.dFechaEmision and self.dFechaVencimiento and self.dFechaVencimiento < self.dFechaEmision:
            self.update({'dFechaVencimiento': self.dFechaEmision + timedelta(days=30)})
            return {
                'warning': {
                    'title': 'Fechas incorrectas',
                    'message': 'El vencimiento era anterior a la emisión; se ha puesto a 30 días desde la emisión.'
                }
            }
