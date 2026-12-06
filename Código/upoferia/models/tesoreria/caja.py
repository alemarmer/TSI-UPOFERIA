from odoo import models, fields, api


class Caja(models.Model):
    _name = 'upoferia.caja'
    _description = 'Caja o punto de cobro'
    _rec_name = 'sNombre'
    _order = 'sNombre'

    sNombre = fields.Char(string="Nombre", required=True, help="Identificador único de la caja")
    sUbicacion = fields.Char(string="Ubicación")
    bActiva = fields.Boolean(string="Activa", default=True)
    # Campos calculados
    fIngresos = fields.Float(string="Entradas", digits=(10, 2), compute='_compute_saldo', store=True)
    fGastos = fields.Float(string="Salidas", digits=(10, 2), compute='_compute_saldo', store=True)
    fSaldo = fields.Float(string="Saldo", digits=(10, 2), compute='_compute_saldo', store=True,
                          help="Efectivo que debería haber en la caja según los movimientos confirmados")
    iNumMovimientos = fields.Integer(string="Nº de movimientos", compute='_compute_saldo', store=True)
    # Relaciones
    movimiento_ids = fields.One2many('upoferia.movimiento', 'caja_id', string="Movimientos")

    _sql_constraints = [
        ('nombre_unique', 'UNIQUE("sNombre")', 'Ya existe una caja con ese nombre.'),
    ]

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    @api.constrains('sNombre')
    def _check_nombre(self):
        for record in self:
            if not record.sNombre.strip():
                raise models.ValidationError('El nombre de la caja no puede estar vacío.')

    @api.constrains('sNombre')
    def _check_longitud_nombre(self):
        for record in self:
            if not (3 <= len(record.sNombre.strip()) <= 40):
                raise models.ValidationError('El nombre de la caja debe tener entre 3 y 40 caracteres.')

    @api.constrains('sNombre')
    def _check_nombre_repetido(self):
        for record in self:
            if self.search_count([('id', '!=', record.id), ('sNombre', '=ilike', record.sNombre.strip())]):
                raise models.ValidationError('Ya existe una caja «%s» (sin distinguir mayúsculas).' % record.sNombre)

    @api.constrains('bActiva', 'sUbicacion')
    def _check_ubicacion(self):
        for record in self:
            if record.bActiva and not (record.sUbicacion or '').strip():
                raise models.ValidationError('Una caja activa debe indicar dónde está (por ejemplo, «Barra principal»).')

    @api.constrains('bActiva')
    def _check_desactivar_con_saldo(self):
        for record in self:
            if not record.bActiva and abs(record.fSaldo) > 0.005:
                raise models.ValidationError('La caja «%s» todavía tiene %.2f € de saldo: haz el arqueo antes de '
                                      'desactivarla.' % (record.sNombre, record.fSaldo))

    # ------------------------------------------------------------------
    # Reglas de negocio
    # ------------------------------------------------------------------
    @api.depends('movimiento_ids.selEstado', 'movimiento_ids.fImporteFirmado')
    def _compute_saldo(self):
        for record in self:
            confirmados = record.movimiento_ids.filtered(lambda m: m.selEstado == 'confirmado')
            record.fIngresos = sum(confirmados.filtered(lambda m: m.selNaturaleza == 'ingreso').mapped('fImporte'))
            record.fGastos = sum(confirmados.filtered(lambda m: m.selNaturaleza == 'gasto').mapped('fImporte'))
            record.fSaldo = sum(confirmados.mapped('fImporteFirmado'))
            record.iNumMovimientos = len(record.movimiento_ids)

    def btn_activar(self):
        for record in self:
            record.update({'bActiva': True})

    def btn_desactivar(self):
        for record in self:
            record.update({'bActiva': False})

    def unlink(self):
        if self.mapped('movimiento_ids'):
            raise models.ValidationError('No se pueden borrar cajas con movimientos; desactívalas.')
        return super().unlink()

    @api.onchange('sNombre', 'sUbicacion')
    def onchange_textos(self):
        if self.sNombre:
            nombre = ' '.join(self.sNombre.split())
            self.update({'sNombre': nombre[:1].upper() + nombre[1:]})
        if self.sUbicacion:
            self.update({'sUbicacion': ' '.join(self.sUbicacion.split())})

    @api.onchange('bActiva')
    def onchange_activa(self):
        if not self.bActiva:
            return {
                'warning': {
                    'title': 'Caja desactivada',
                    'message': 'La caja no podrá usarse en nuevos movimientos, pero se conservan los que ya tiene.'
                }
            }
