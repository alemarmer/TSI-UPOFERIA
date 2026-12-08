from odoo import models, fields, api


class TipoProducto(models.Model):

    _name = 'upoferia.tipo_producto'
    _description = 'Tipo de producto'
    _rec_name = 'sNombre'
    _order = 'sRuta'

    sNombre = fields.Char(string="Nombre", required=True, help="Identificador único del tipo de producto")
    # Campos calculados
    sRuta = fields.Char(string="Ruta", compute='_compute_ruta', store=True, recursive=True,
                        help="Nombre completo con sus tipos padre, p. ej. «Bebidas / Refrescos»")
    iNivel = fields.Integer(string="Nivel", compute='_compute_ruta', store=True, recursive=True)
    iNumProductos = fields.Integer(string="Nº de productos", compute='_compute_num_productos', store=True)

    # Relaciones
    padre_id = fields.Many2one('upoferia.tipo_producto', string="Tipo padre", ondelete='restrict')
    hijo_ids = fields.One2many('upoferia.tipo_producto', 'padre_id', string="Subtipos")
    producto_ids = fields.One2many('upoferia.producto', 'tipo_producto_id', string="Productos")

    _sql_constraints = [
        ('nombre_unique', 'UNIQUE("sNombre")', 'Ya existe un tipo de producto con ese nombre.'),
    ]

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    @api.constrains('sNombre')
    def _check_nombre(self):
        for record in self:
            if not record.sNombre.strip():
                raise models.ValidationError('El nombre del tipo de producto no puede estar vacío.')

    @api.constrains('sNombre')
    def _check_longitud_nombre(self):
        for record in self:
            if not (3 <= len(record.sNombre.strip()) <= 40):
                raise models.ValidationError('El nombre del tipo de producto debe tener entre 3 y 40 caracteres.')

    @api.constrains('sNombre')
    def _check_nombre_repetido(self):
        for record in self:
            if self.search_count([('id', '!=', record.id), ('sNombre', '=ilike', record.sNombre.strip())]):
                raise models.ValidationError('Ya existe un tipo de producto «%s» (sin distinguir mayúsculas).'
                                      % record.sNombre)

    @api.constrains('padre_id')
    def _check_jerarquia(self):
        # _has_cycle() recorre la relación padre_id con el ORM y detecta bucles (A → B → A)
        if self._has_cycle('padre_id'):
            raise models.ValidationError('Un tipo de producto no puede ser padre de sí mismo ni de sus antepasados.')

    @api.constrains('padre_id')
    def _check_profundidad(self):
        for record in self:
            if record.iNivel > 3:
                raise models.ValidationError('La jerarquía de tipos admite como máximo 3 niveles '
                                      '(p. ej. Bebidas / Refrescos / Sin azúcar).')

    # ------------------------------------------------------------------
    # Reglas de negocio
    # ------------------------------------------------------------------
    @api.depends('sNombre', 'padre_id.sRuta')
    def _compute_ruta(self):
        for record in self:
            if record.padre_id:
                record.sRuta = '%s / %s' % (record.padre_id.sRuta, record.sNombre)
                record.iNivel = record.padre_id.iNivel + 1
            else:
                record.sRuta = record.sNombre
                record.iNivel = 1

    @api.depends('producto_ids')
    def _compute_num_productos(self):
        for record in self:
            record.iNumProductos = len(record.producto_ids)

    def btn_mover_productos_al_padre(self):
        """Pasa los productos de este subtipo a su tipo padre (útil antes de eliminar el subtipo)."""
        for record in self:
            if not record.padre_id:
                raise models.ValidationError('«%s» no tiene tipo padre al que mover los productos.' % record.sNombre)
            record.producto_ids.write({'tipo_producto_id': record.padre_id.id})

    def unlink(self):
        if self.mapped('producto_ids'):
            raise models.ValidationError('No se pueden borrar tipos con productos; muévelos antes a otro tipo.')
        if self.mapped('hijo_ids') - self:
            raise models.ValidationError('No se pueden borrar tipos que tienen subtipos.')
        return super().unlink()

    @api.onchange('sNombre')
    def onchange_nombre(self):
        if self.sNombre:
            self.update({'sNombre': ' '.join(self.sNombre.split()).capitalize()})

    @api.onchange('padre_id')
    def onchange_padre(self):
        if self.padre_id and self.padre_id.iNivel >= 3:
            self.update({'padre_id': False})
            return {
                'warning': {
                    'title': 'Demasiados niveles',
                    'message': 'El tipo elegido ya está en el tercer nivel; no puede tener subtipos.'
                }
            }
