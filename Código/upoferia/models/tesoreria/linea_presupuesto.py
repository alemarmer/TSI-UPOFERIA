from odoo import models, fields, api


class LineaPresupuesto(models.Model):
    _name = 'upoferia.linea_presupuesto'
    _description = 'Línea de presupuesto'
    _rec_name = 'sConcepto'
    _order = 'presupuesto_id desc, selTipo desc, sConcepto'

    sConcepto = fields.Char(string="Concepto", required=True, help="Identifica la línea dentro de su presupuesto")
    selTipo = fields.Selection([('ingreso', 'Ingreso'),
                             ('gasto', 'Gasto'),],
                            'Tipo', required=True)
    fImportePrevisto = fields.Float(string="Importe previsto", required=True, digits=(10, 2))
    # Campos calculados
    fImporteRealizado = fields.Float(string="Importe realizado", digits=(10, 2), compute='_compute_realizado', store=True)
    fDesviacion = fields.Float(string="Desviación", digits=(10, 2), compute='_compute_desviacion', store=True,
                               help="Realizado menos previsto")
    fPorcentajeEjecucion = fields.Float(string="Ejecución (%)", digits=(5, 2), compute='_compute_desviacion', store=True)
    bExcedida = fields.Boolean(string="Excedida", compute='_compute_desviacion', store=True,
                               help="Línea de gasto en la que ya se ha gastado más de lo previsto")
    selEstadoPresupuesto = fields.Selection(related='presupuesto_id.selEstado', string="Estado del presupuesto")
    # Relaciones
    presupuesto_id = fields.Many2one('upoferia.presupuesto', string="Presupuesto", required=True, ondelete='cascade')
    categoria_economica_id = fields.Many2one('upoferia.categoria_economica', string="Categoría económica", required=True)
    movimiento_ids = fields.One2many('upoferia.movimiento', 'linea_presupuesto_id', string="Movimientos")
    # Relaciones con modelos de otro grupo
    # PENDIENTE DE MERGE (Pablo, Compras): descomentar cuando exista el modelo de transacción
    # transaccion_ids = fields.One2many('upoferia.transaccion', 'linea_presupuesto_id', string="Transacciones")  # TRANSACCION (ejercicio_presupuesto, concepto_linea_presupuesto)

    _sql_constraints = [
        ('concepto_presupuesto_unique', 'UNIQUE("presupuesto_id", "sConcepto")',
         'Ya existe una línea con ese concepto en este presupuesto.'),
    ]

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    @api.constrains('sConcepto')
    def _check_concepto(self):
        for record in self:
            if len(record.sConcepto.strip()) < 3:
                raise models.ValidationError('El concepto de la línea de presupuesto debe tener al menos 3 caracteres.')

    @api.constrains('sConcepto', 'presupuesto_id')
    def _check_concepto_repetido(self):
        for record in self:
            if self.search_count([('id', '!=', record.id),
                                  ('presupuesto_id', '=', record.presupuesto_id.id),
                                  ('sConcepto', '=ilike', record.sConcepto.strip())]):
                raise models.ValidationError('El presupuesto ya tiene una línea «%s» (sin distinguir mayúsculas).'
                                      % record.sConcepto)

    @api.constrains('fImportePrevisto')
    def _check_importe_previsto(self):
        for record in self:
            if record.fImportePrevisto < 0:
                raise models.ValidationError('El importe previsto no puede ser negativo; indica si es ingreso o gasto '
                                      'con el campo «Tipo».')

    @api.constrains('selTipo', 'categoria_economica_id')
    def _check_categoria(self):
        for record in self:
            if record.categoria_economica_id.selTipo != record.selTipo:
                raise models.ValidationError('La categoría «%s» es de %s y la línea es de %s.'
                                      % (record.categoria_economica_id.sNombre,
                                         record.categoria_economica_id.selTipo, record.selTipo))

    @api.constrains('sConcepto', 'selTipo', 'fImportePrevisto', 'categoria_economica_id', 'presupuesto_id')
    def _check_presupuesto_editable(self):
        for record in self:
            if record.presupuesto_id.selEstado != 'borrador':
                raise models.ValidationError('El presupuesto «%s» ya está %s: sus líneas no se pueden modificar.'
                                      % (record.presupuesto_id.sNombre, record.presupuesto_id.selEstado))

    # ------------------------------------------------------------------
    # Reglas de negocio
    # ------------------------------------------------------------------
    @api.depends('movimiento_ids.selEstado', 'movimiento_ids.fImporte')
    def _compute_realizado(self):
        for record in self:
            confirmados = record.movimiento_ids.filtered(lambda m: m.selEstado == 'confirmado')
            record.fImporteRealizado = sum(confirmados.mapped('fImporte'))

    @api.depends('fImportePrevisto', 'fImporteRealizado', 'selTipo')
    def _compute_desviacion(self):
        for record in self:
            record.fDesviacion = record.fImporteRealizado - record.fImportePrevisto
            record.fPorcentajeEjecucion = (record.fImporteRealizado / record.fImportePrevisto * 100
                                           if record.fImportePrevisto else 0.0)
            record.bExcedida = record.selTipo == 'gasto' and record.fImporteRealizado > record.fImportePrevisto

    def btn_imputar_movimientos(self):
        """Busca los movimientos confirmados de la misma categoría y del periodo del presupuesto
        que aún no están en ninguna línea, y los imputa a esta."""
        for record in self:
            if record.presupuesto_id.selEstado != 'aprobado':
                raise models.ValidationError('Solo se pueden imputar movimientos a presupuestos aprobados.')
            pendientes = self.env['upoferia.movimiento'].search([
                ('selEstado', '=', 'confirmado'),
                ('linea_presupuesto_id', '=', False),
                ('categoria_economica_id', '=', record.categoria_economica_id.id),
                ('dFecha', '>=', record.presupuesto_id.dFechaInicio),
                ('dFecha', '<=', record.presupuesto_id.dFechaFin),
            ])
            if not pendientes:
                raise models.ValidationError('No hay movimientos confirmados de «%s» sin imputar en ese periodo.'
                                      % record.categoria_economica_id.sNombre)
            pendientes.write({'linea_presupuesto_id': record.id})

    def unlink(self):
        for record in self:
            if record.presupuesto_id.selEstado != 'borrador':
                raise models.ValidationError('No se pueden borrar líneas de un presupuesto %s.' % record.presupuesto_id.selEstado)
            if record.movimiento_ids:
                raise models.ValidationError('La línea «%s» tiene movimientos imputados y no se puede borrar.'
                                      % record.sConcepto)
        return super().unlink()

    @api.onchange('selTipo')
    def onchange_tipo(self):
        if self.categoria_economica_id and self.categoria_economica_id.selTipo != self.selTipo:
            self.update({'categoria_economica_id': False})
            return {
                'warning': {
                    'title': 'Categoría quitada',
                    'message': 'La categoría elegida no era de %s; elige otra.' % self.selTipo
                }
            }

    @api.onchange('fImportePrevisto')
    def onchange_importe_previsto(self):
        if self.fImportePrevisto < 0:
            self.update({'fImportePrevisto': abs(self.fImportePrevisto)})
            return {
                'warning': {
                    'title': 'Importe negativo',
                    'message': 'El importe se guarda siempre en positivo. Para un gasto, elige «Gasto» en el campo «Tipo».'
                }
            }
        if self.fImportePrevisto == 0:
            return {
                'warning': {
                    'title': 'Importe a cero',
                    'message': 'La línea tiene un importe previsto de 0 €. Comprueba que es correcto.'
                }
            }
