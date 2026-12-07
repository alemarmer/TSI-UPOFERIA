from odoo import models, fields, api
import re

# Alérgenos de declaración obligatoria (Reglamento UE 1169/2011)
ALERGENOS_VALIDOS = {'gluten', 'crustaceos', 'huevo', 'pescado', 'cacahuete', 'soja', 'lacteos', 'frutos de cascara',
                     'apio', 'mostaza', 'sesamo', 'sulfitos', 'altramuces', 'moluscos'}
PRECIO_MAXIMO = 500


class Producto(models.Model):

    _name = 'upoferia.producto'
    _description = 'Producto de barra'
    _rec_name = 'sNombre'
    _order = 'sNombre'

    sCodigoInterno = fields.Char(string="Código interno", required=True, help="Identificador único del producto")
    sNombre = fields.Char(string="Nombre", required=True)
    sAlergenos = fields.Char(string="Alérgenos", help="Separados por comas, p. ej. «gluten, lacteos»")
    fPrecioSocio = fields.Float(string="Precio socio", digits=(10, 2))
    iXpOtorgada = fields.Integer(string="XP otorgada", default=0)
    bActivo = fields.Boolean(string="A la venta", default=True)
    # Campos calculados
    iUnidadesVendidas = fields.Integer(string="Unidades vendidas", compute='_compute_ventas', store=True)
    fTotalVendido = fields.Float(string="Total vendido", digits=(10, 2), compute='_compute_ventas', store=True)

    # Relaciones
    tipo_producto_id = fields.Many2one('upoferia.tipo_producto', string="Tipo de producto", required=True)
    linea_ticket_ids = fields.One2many('upoferia.linea_ticket', 'producto_id', string="Líneas de ticket")
    # Relaciones con modelos de otro grupo
    # PENDIENTE DE MERGE (Pablo, Compras): descomentar cuando existan los modelos de marca y línea de transacción
    # marca_id = fields.Many2one('upoferia.marca', string="Marca")  # MARCA (nombre_marca)
    # linea_transaccion_ids = fields.One2many('upoferia.linea_transaccion', 'producto_id', string="Líneas de transacción")  # LINEA_TRANSACCION (codigo_interno_producto)

    _sql_constraints = [
        ('codigo_interno_unique', 'UNIQUE("sCodigoInterno")', 'Ya existe un producto con ese código interno.'),
    ]

    @staticmethod
    def _lista_alergenos(texto):
        return [a.strip().lower() for a in (texto or '').split(',') if a.strip()]

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    @api.constrains('sCodigoInterno')
    def _check_codigo_interno(self):
        for record in self:
            if not re.fullmatch(r'[A-Z0-9_-]{3,20}', record.sCodigoInterno or ''):
                raise models.ValidationError('El código interno «%s» debe tener de 3 a 20 caracteres: letras mayúsculas, '
                                      'números, guiones y guiones bajos, sin espacios.' % record.sCodigoInterno)

    @api.constrains('sNombre')
    def _check_nombre(self):
        for record in self:
            if not record.sNombre.strip():
                raise models.ValidationError('El nombre del producto no puede estar vacío.')

    @api.constrains('fPrecioSocio', 'bActivo')
    def _check_precio_socio(self):
        for record in self:
            if record.fPrecioSocio < 0:
                raise models.ValidationError('El precio de socio no puede ser negativo.')
            if record.fPrecioSocio > PRECIO_MAXIMO:
                raise models.ValidationError('El precio de un producto de barra no puede superar %s €.' % PRECIO_MAXIMO)
            if record.bActivo and record.fPrecioSocio == 0:
                raise models.ValidationError('Un producto a la venta debe tener precio.')

    @api.constrains('iXpOtorgada')
    def _check_xp_otorgada(self):
        for record in self:
            if record.iXpOtorgada < 0:
                raise models.ValidationError('La experiencia otorgada no puede ser negativa.')

    @api.constrains('sAlergenos')
    def _check_alergenos(self):
        for record in self:
            desconocidos = [a for a in self._lista_alergenos(record.sAlergenos) if a not in ALERGENOS_VALIDOS]
            if desconocidos:
                raise models.ValidationError('Alérgenos no reconocidos: %s. Usa los 14 de declaración obligatoria '
                                      '(gluten, lacteos, huevo, frutos de cascara…).' % ', '.join(desconocidos))

    @api.constrains('tipo_producto_id')
    def _check_tipo_hoja(self):
        for record in self:
            if record.tipo_producto_id.hijo_ids:
                raise models.ValidationError('«%s» tiene subtipos: asigna el producto al subtipo concreto.'
                                      % record.tipo_producto_id.sNombre)

    # ------------------------------------------------------------------
    # Reglas de negocio
    # ------------------------------------------------------------------
    @api.depends('linea_ticket_ids.iCantidad', 'linea_ticket_ids.fSubtotal')
    def _compute_ventas(self):
        for record in self:
            record.iUnidadesVendidas = sum(record.linea_ticket_ids.mapped('iCantidad'))
            record.fTotalVendido = sum(record.linea_ticket_ids.mapped('fSubtotal'))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('sCodigoInterno'):
                vals['sCodigoInterno'] = vals['sCodigoInterno'].strip().upper().replace(' ', '_')
        return super().create(vals_list)

    def write(self, vals):
        if 'sCodigoInterno' in vals and self.filtered('linea_ticket_ids'):
            raise models.ValidationError('No se puede cambiar el código de un producto que ya se ha vendido.')
        return super().write(vals)

    @api.model
    def _retirar_sin_precio(self):
        """Se ejecuta al instalar o actualizar el módulo (data/tesoreria/actualizar_datos.xml): los productos
        anteriores a bActivo quedan «a la venta»; los que no tienen precio se retiran para que cumplan la validación."""
        self.search([('bActivo', '=', True), ('fPrecioSocio', '<=', 0)]).write({'bActivo': False})

    def unlink(self):
        if self.mapped('linea_ticket_ids'):
            raise models.ValidationError('No se pueden borrar productos que ya se han vendido; retíralos de la venta.')
        return super().unlink()

    def btn_activar(self):
        for record in self:
            record.update({'bActivo': True})

    def btn_desactivar(self):
        for record in self:
            record.update({'bActivo': False})

    @api.onchange('sCodigoInterno')
    def onchange_codigo_interno(self):
        if self.sCodigoInterno:
            self.update({'sCodigoInterno': self.sCodigoInterno.strip().upper().replace(' ', '_')})

    @api.onchange('sNombre')
    def onchange_nombre(self):
        if self.sNombre:
            nombre = ' '.join(self.sNombre.split())
            self.update({'sNombre': nombre[:1].upper() + nombre[1:]})
            if not self.sCodigoInterno:
                # Propone un código a partir del nombre: «Caña de cerveza» → «CANA_DE_CERVEZA»
                codigo = re.sub(r'[^A-Z0-9]+', '_', nombre.upper().translate(str.maketrans('ÁÉÍÓÚÜÑ', 'AEIOUUN')))
                self.update({'sCodigoInterno': codigo.strip('_')[:20]})

    @api.onchange('sAlergenos')
    def onchange_alergenos(self):
        if self.sAlergenos:
            alergenos = self._lista_alergenos(self.sAlergenos.translate(str.maketrans('áéíóú', 'aeiou')))
            self.update({'sAlergenos': ', '.join(dict.fromkeys(alergenos))})

    @api.onchange('fPrecioSocio')
    def onchange_precio_socio(self):
        if self.fPrecioSocio < 0:
            self.update({'fPrecioSocio': 0.0})
            return {
                'warning': {
                    'title': 'Precio incorrecto',
                    'message': 'El precio de socio no puede ser negativo.'
                }
            }

    @api.onchange('iXpOtorgada')
    def onchange_xp_otorgada(self):
        if self.iXpOtorgada < 0:
            self.update({'iXpOtorgada': 0})
            return {
                'warning': {
                    'title': 'Experiencia incorrecta',
                    'message': 'La experiencia otorgada no puede ser negativa.'
                }
            }
        if self.iXpOtorgada > 500:
            return {
                'warning': {
                    'title': 'Experiencia elevada',
                    'message': 'Este producto da %s puntos de experiencia por unidad. Comprueba que no es una errata.'
                               % self.iXpOtorgada
                }
            }
