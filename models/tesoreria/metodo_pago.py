from odoo import models, fields, api


class MetodoPago(models.Model):
    _name = 'upoferia.metodo_pago'
    _description = 'Método de pago'
    _rec_name = 'sNombre'
    _order = 'sNombre'

    sNombre = fields.Char(string="Nombre", required=True, help="Identificador único del método de pago")
    fComisionPorcentaje = fields.Float(string="Comisión (%)", digits=(5, 2), default=0.0)
    bActivo = fields.Boolean(string="Activo", default=True)
    # Campos calculados
    iNumMovimientos = fields.Integer(string="Nº de movimientos", compute='_compute_resumen', store=True)
    fTotalMovido = fields.Float(string="Total movido", digits=(10, 2), compute='_compute_resumen', store=True,
                                help="Suma de los importes de los movimientos confirmados")
    fTotalComisiones = fields.Float(string="Total en comisiones", digits=(10, 2), compute='_compute_resumen', store=True)
    # Relaciones
    movimiento_ids = fields.One2many('upoferia.movimiento', 'metodo_pago_id', string="Movimientos")

    _sql_constraints = [
        ('nombre_unique', 'UNIQUE("sNombre")', 'Ya existe un método de pago con ese nombre.'),
    ]

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    @api.constrains('sNombre')
    def _check_nombre(self):
        for record in self:
            if not record.sNombre.strip():
                raise models.ValidationError('El nombre del método de pago no puede estar vacío.')

    @api.constrains('sNombre')
    def _check_longitud_nombre(self):
        for record in self:
            if not (3 <= len(record.sNombre.strip()) <= 30):
                raise models.ValidationError('El nombre del método de pago debe tener entre 3 y 30 caracteres.')

    @api.constrains('sNombre')
    def _check_nombre_repetido(self):
        for record in self:
            if self.search_count([('id', '!=', record.id), ('sNombre', '=ilike', record.sNombre.strip())]):
                raise models.ValidationError('Ya existe un método de pago «%s» (sin distinguir mayúsculas).' % record.sNombre)

    @api.constrains('fComisionPorcentaje')
    def _check_comision_porcentaje(self):
        for record in self:
            if not (0 <= record.fComisionPorcentaje <= 100):
                raise models.ValidationError('La comisión debe estar entre 0 y 100 %.')

    @api.constrains('bActivo')
    def _check_ultimo_activo(self):
        for record in self.filtered(lambda r: not r.bActivo):
            if not self.search_count([('bActivo', '=', True)]):
                raise models.ValidationError('Debe quedar al menos un método de pago activo.')

    # ------------------------------------------------------------------
    # Reglas de negocio
    # ------------------------------------------------------------------
    @api.depends('movimiento_ids.selEstado', 'movimiento_ids.fImporte', 'movimiento_ids.fComision')
    def _compute_resumen(self):
        for record in self:
            confirmados = record.movimiento_ids.filtered(lambda m: m.selEstado == 'confirmado')
            record.iNumMovimientos = len(record.movimiento_ids)
            record.fTotalMovido = sum(confirmados.mapped('fImporte'))
            record.fTotalComisiones = sum(confirmados.mapped('fComision'))

    def btn_activar(self):
        for record in self:
            record.update({'bActivo': True})

    def btn_desactivar(self):
        for record in self:
            record.update({'bActivo': False})

    def unlink(self):
        if self.mapped('movimiento_ids'):
            raise models.ValidationError('No se pueden borrar métodos de pago que ya se han usado; desactívalos.')
        return super().unlink()

    @api.onchange('sNombre')
    def onchange_nombre(self):
        if self.sNombre:
            nombre = ' '.join(self.sNombre.split())
            self.update({'sNombre': nombre[:1].upper() + nombre[1:]})

    @api.onchange('fComisionPorcentaje')
    def onchange_comision_porcentaje(self):
        if self.fComisionPorcentaje < 0:
            self.update({'fComisionPorcentaje': 0.0})
        if self.fComisionPorcentaje > 10:
            return {
                'warning': {
                    'title': 'Comisión elevada',
                    'message': 'Una comisión del %s %% es muy alta para un método de pago. Comprueba que es correcta.'
                               % self.fComisionPorcentaje
                }
            }

    @api.onchange('bActivo')
    def onchange_activo(self):
        if not self.bActivo:
            return {
                'warning': {
                    'title': 'Método de pago desactivado',
                    'message': 'No podrá usarse en nuevos movimientos, pero se conservan los que ya lo usan.'
                }
            }
