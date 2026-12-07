from odoo import models, fields, api

IMPORTE_MAXIMO = 5000


class TipoCuota(models.Model):
    _name = 'upoferia.tipo_cuota'
    _description = 'Tipo de cuota'
    _rec_name = 'sNombre'
    _order = 'sNombre'

    sNombre = fields.Char(string="Nombre", required=True, help="Identificador único del tipo de cuota")
    fImporte = fields.Float(string="Importe", required=True, digits=(10, 2))
    bActivo = fields.Boolean(string="Activo", default=True)
    # Campos calculados
    iNumCuotas = fields.Integer(string="Nº de cuotas", compute='_compute_resumen', store=True)
    fRecaudado = fields.Float(string="Recaudado", digits=(10, 2), compute='_compute_resumen', store=True)
    fPendienteCobro = fields.Float(string="Pendiente de cobro", digits=(10, 2), compute='_compute_resumen', store=True)
    # Relaciones
    cuota_ids = fields.One2many('upoferia.cuota', 'tipo_cuota_id', string="Cuotas")

    _sql_constraints = [
        ('nombre_unique', 'UNIQUE("sNombre")', 'Ya existe un tipo de cuota con ese nombre.'),
    ]

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    @api.constrains('sNombre')
    def _check_nombre(self):
        for record in self:
            if not record.sNombre.strip():
                raise models.ValidationError('El nombre del tipo de cuota no puede estar vacío.')

    @api.constrains('sNombre')
    def _check_longitud_nombre(self):
        for record in self:
            if not (3 <= len(record.sNombre.strip()) <= 50):
                raise models.ValidationError('El nombre del tipo de cuota debe tener entre 3 y 50 caracteres.')

    @api.constrains('sNombre')
    def _check_nombre_repetido(self):
        for record in self:
            if self.search_count([('id', '!=', record.id), ('sNombre', '=ilike', record.sNombre.strip())]):
                raise models.ValidationError('Ya existe un tipo de cuota «%s» (sin distinguir mayúsculas).' % record.sNombre)

    @api.constrains('fImporte')
    def _check_importe(self):
        for record in self:
            if record.fImporte <= 0:
                raise models.ValidationError('El importe del tipo de cuota debe ser mayor que 0.')

    @api.constrains('fImporte')
    def _check_importe_maximo(self):
        for record in self:
            if record.fImporte > IMPORTE_MAXIMO:
                raise models.ValidationError('El importe de una cuota no puede superar los %s €.' % IMPORTE_MAXIMO)

    # ------------------------------------------------------------------
    # Reglas de negocio
    # ------------------------------------------------------------------
    @api.depends('cuota_ids.fImportePagado', 'cuota_ids.fImportePendiente')
    def _compute_resumen(self):
        for record in self:
            record.iNumCuotas = len(record.cuota_ids)
            record.fRecaudado = sum(record.cuota_ids.mapped('fImportePagado'))
            record.fPendienteCobro = sum(record.cuota_ids.mapped('fImportePendiente'))

    def btn_actualizar_cuotas_pendientes(self):
        """Aplica el importe actual a las cuotas de este tipo que todavía no tienen ningún pago."""
        for record in self:
            sin_pagos = record.cuota_ids.filtered(lambda c: c.fImportePagado == 0)
            if not sin_pagos:
                raise models.ValidationError('No hay cuotas de «%s» sin pagos que actualizar.' % record.sNombre)
            sin_pagos.write({'fImporteBase': record.fImporte})

    def btn_activar(self):
        for record in self:
            record.update({'bActivo': True})

    def btn_desactivar(self):
        for record in self:
            record.update({'bActivo': False})

    def unlink(self):
        if self.mapped('cuota_ids'):
            raise models.ValidationError('No se pueden borrar tipos de cuota que ya tienen cuotas emitidas; desactívalos.')
        return super().unlink()

    @api.onchange('sNombre')
    def onchange_nombre(self):
        if self.sNombre:
            nombre = ' '.join(self.sNombre.split())
            self.update({'sNombre': nombre[:1].upper() + nombre[1:]})

    @api.onchange('fImporte')
    def onchange_importe(self):
        if self.fImporte < 0:
            self.update({'fImporte': abs(self.fImporte)})
            return {
                'warning': {
                    'title': 'Importe negativo',
                    'message': 'El importe de una cuota no puede ser negativo; se ha pasado a positivo.'
                }
            }
        if self._origin.id and self._origin.fImporte and self.fImporte != self._origin.fImporte:
            return {
                'warning': {
                    'title': 'Cambio de importe',
                    'message': 'El importe pasa de %.2f € a %.2f €. Afectará a las cuotas que se emitan a partir de ahora, '
                               'no a las ya emitidas (usa «Actualizar cuotas sin pagos» si quieres aplicarlo a esas).'
                               % (self._origin.fImporte, self.fImporte)
                }
            }
