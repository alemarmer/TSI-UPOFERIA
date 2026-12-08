from odoo import models, fields, api


class Bonificacion(models.Model):
    _name = 'upoferia.bonificacion'
    _description = 'Bonificación aplicable a cuotas'
    _rec_name = 'sNombre'
    _order = 'fPorcentajeDescuento desc'

    sNombre = fields.Char(string="Nombre", required=True, help="Identificador único de la bonificación")
    fPorcentajeDescuento = fields.Float(string="Porcentaje de descuento", required=True, digits=(5, 2))
    bActiva = fields.Boolean(string="Activa", default=True)
    # Campos calculados
    iNumCuotas = fields.Integer(string="Nº de cuotas", compute='_compute_resumen', store=True)
    fTotalDescontado = fields.Float(string="Total descontado", digits=(10, 2), compute='_compute_resumen', store=True)
    # Relaciones
    cuota_ids = fields.One2many('upoferia.cuota', 'bonificacion_id', string="Cuotas")

    _sql_constraints = [
        ('nombre_unique', 'UNIQUE("sNombre")', 'Ya existe una bonificación con ese nombre.'),
    ]

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    @api.constrains('sNombre')
    def _check_nombre(self):
        for record in self:
            if not record.sNombre.strip():
                raise models.ValidationError('El nombre de la bonificación no puede estar vacío.')

    @api.constrains('sNombre')
    def _check_longitud_nombre(self):
        for record in self:
            if not (3 <= len(record.sNombre.strip()) <= 50):
                raise models.ValidationError('El nombre de la bonificación debe tener entre 3 y 50 caracteres.')

    @api.constrains('sNombre')
    def _check_nombre_con_letras(self):
        for record in self:
            if not any(c.isalpha() for c in record.sNombre):
                raise models.ValidationError('El nombre de la bonificación debe contener letras (por ejemplo, «Jubilado»).')

    @api.constrains('sNombre')
    def _check_nombre_repetido(self):
        for record in self:
            if self.search_count([('id', '!=', record.id), ('sNombre', '=ilike', record.sNombre.strip())]):
                raise models.ValidationError('Ya existe una bonificación «%s» (sin distinguir mayúsculas).' % record.sNombre)

    @api.constrains('fPorcentajeDescuento')
    def _check_porcentaje_descuento(self):
        for record in self:
            if not (0 < record.fPorcentajeDescuento <= 100):
                raise models.ValidationError('El porcentaje de descuento debe estar entre 0 y 100.')

    # ------------------------------------------------------------------
    # Reglas de negocio
    # ------------------------------------------------------------------
    @api.depends('cuota_ids.fDescuento')
    def _compute_resumen(self):
        for record in self:
            record.iNumCuotas = len(record.cuota_ids)
            record.fTotalDescontado = sum(record.cuota_ids.mapped('fDescuento'))

    def write(self, vals):
        if 'fPorcentajeDescuento' in vals:
            for record in self:
                if record.cuota_ids.filtered(lambda c: c.fImportePagado > 0):
                    raise models.ValidationError('La bonificación «%s» ya se ha aplicado a cuotas pagadas: crea una nueva '
                                          'en lugar de cambiar su porcentaje.' % record.sNombre)
        return super().write(vals)

    def unlink(self):
        if self.mapped('cuota_ids'):
            raise models.ValidationError('No se pueden borrar bonificaciones aplicadas a cuotas; desactívalas.')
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

    @api.onchange('fPorcentajeDescuento')
    def onchange_porcentaje_descuento(self):
        if self.fPorcentajeDescuento < 0:
            self.update({'fPorcentajeDescuento': abs(self.fPorcentajeDescuento)})
        if self.fPorcentajeDescuento > 100:
            self.update({'fPorcentajeDescuento': 100})
        if self.fPorcentajeDescuento == 100:
            return {
                'warning': {
                    'title': 'Bonificación total',
                    'message': 'Un descuento del 100 % deja la cuota a 0 €. Comprueba que es correcto.'
                }
            }
        if self.fPorcentajeDescuento > 50:
            return {
                'warning': {
                    'title': 'Descuento elevado',
                    'message': 'El descuento supera el 50 %. Comprueba que es correcto.'
                }
            }
