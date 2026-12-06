from odoo import models, fields, api


class CategoriaEconomica(models.Model):
    _name = 'upoferia.categoria_economica'
    _description = 'Categoría económica'
    _rec_name = 'sNombre'
    _order = 'selTipo desc, sNombre'

    sNombre = fields.Char(string="Nombre", required=True, help="Identificador único de la categoría económica")
    selTipo = fields.Selection([('ingreso', 'Ingreso'),
                             ('gasto', 'Gasto'),],
                            'Tipo', required=True)
    # Campos calculados
    fTotalPrevisto = fields.Float(string="Total previsto", digits=(10, 2), compute='_compute_totales', store=True,
                                  help="Suma de lo previsto en las líneas de presupuesto de esta categoría")
    fTotalRealizado = fields.Float(string="Total realizado", digits=(10, 2), compute='_compute_totales', store=True,
                                   help="Suma de los movimientos confirmados de esta categoría")
    iNumMovimientos = fields.Integer(string="Nº de movimientos", compute='_compute_totales', store=True)
    # Relaciones
    linea_presupuesto_ids = fields.One2many('upoferia.linea_presupuesto', 'categoria_economica_id', string="Líneas de presupuesto")
    movimiento_ids = fields.One2many('upoferia.movimiento', 'categoria_economica_id', string="Movimientos")

    _sql_constraints = [
        ('nombre_unique', 'UNIQUE("sNombre")', 'Ya existe una categoría económica con ese nombre.'),
    ]

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    @api.constrains('sNombre')
    def _check_nombre(self):
        for record in self:
            if not record.sNombre.strip():
                raise models.ValidationError('El nombre de la categoría económica no puede estar vacío.')

    @api.constrains('sNombre')
    def _check_longitud_nombre(self):
        for record in self:
            if not (3 <= len(record.sNombre.strip()) <= 50):
                raise models.ValidationError('El nombre de la categoría debe tener entre 3 y 50 caracteres.')

    @api.constrains('sNombre')
    def _check_nombre_con_letras(self):
        for record in self:
            if not any(c.isalpha() for c in record.sNombre):
                raise models.ValidationError('El nombre de la categoría debe contener letras.')

    @api.constrains('sNombre')
    def _check_nombre_repetido(self):
        for record in self:
            if self.search_count([('id', '!=', record.id), ('sNombre', '=ilike', record.sNombre.strip())]):
                raise models.ValidationError('Ya existe una categoría «%s» (sin distinguir mayúsculas).' % record.sNombre)

    @api.constrains('selTipo')
    def _check_cambio_tipo(self):
        for record in self:
            if record.movimiento_ids.filtered(lambda m: m.selNaturaleza != record.selTipo) \
                    or record.linea_presupuesto_ids.filtered(lambda l: l.selTipo != record.selTipo):
                raise models.ValidationError('La categoría «%s» ya se usa en movimientos o líneas del otro tipo: '
                                      'no puede pasar a ser de %s.' % (record.sNombre, record.selTipo))

    # ------------------------------------------------------------------
    # Reglas de negocio
    # ------------------------------------------------------------------
    @api.depends('linea_presupuesto_ids.fImportePrevisto', 'movimiento_ids.selEstado', 'movimiento_ids.fImporte')
    def _compute_totales(self):
        for record in self:
            record.fTotalPrevisto = sum(record.linea_presupuesto_ids.mapped('fImportePrevisto'))
            confirmados = record.movimiento_ids.filtered(lambda m: m.selEstado == 'confirmado')
            record.fTotalRealizado = sum(confirmados.mapped('fImporte'))
            record.iNumMovimientos = len(record.movimiento_ids)

    def btn_clasificar_movimientos(self):
        """Asigna esta categoría a los movimientos del mismo tipo que se han quedado sin categoría."""
        for record in self:
            sin_categoria = self.env['upoferia.movimiento'].search([('categoria_economica_id', '=', False),
                                                                   ('selEstado', '=', 'borrador')])
            del_tipo = sin_categoria.filtered(lambda m: m.selNaturaleza == record.selTipo)
            if not del_tipo:
                raise models.ValidationError('No hay movimientos en borrador de %s sin categoría.' % record.selTipo)
            del_tipo.write({'categoria_economica_id': record.id})

    def unlink(self):
        if self.mapped('movimiento_ids') or self.mapped('linea_presupuesto_ids'):
            raise models.ValidationError('No se pueden borrar categorías que se usan en movimientos o presupuestos.')
        return super().unlink()

    @api.onchange('sNombre')
    def onchange_nombre(self):
        if self.sNombre:
            nombre = ' '.join(self.sNombre.split())
            self.update({'sNombre': nombre[:1].upper() + nombre[1:]})

    @api.onchange('selTipo')
    def onchange_tipo(self):
        if self._origin.id and self._origin.selTipo and self.selTipo != self._origin.selTipo:
            return {
                'warning': {
                    'title': 'Cambio de tipo',
                    'message': 'Esta categoría ya existía como «%s». Cambiar su tipo afecta a las líneas de presupuesto '
                               'y movimientos que la usan.' % dict(self._fields['selTipo'].selection).get(self._origin.selTipo)
                }
            }
