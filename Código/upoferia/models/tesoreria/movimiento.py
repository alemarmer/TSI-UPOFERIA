from odoo import models, fields, api

TIPOS_CON_PERIODO = ('liquidacion_cuenta', 'nomina')
# Naturaleza económica de cada tipo de movimiento
NATURALEZA_POR_TIPO = {
    'cuota_socio': 'ingreso',
    'consumo_barra': 'ingreso',
    'liquidacion_cuenta': 'ingreso',
    'cobro_cliente': 'ingreso',
    'nomina': 'gasto',
    'gasto_adelantado': 'gasto',
    'pago_proveedor': 'gasto',
}
# Lo único que puede cambiar en un movimiento confirmado: su estado (para anularlo), la liquidación
# en la que se incluye y la línea de presupuesto a la que se imputa
CAMPOS_EDITABLES_SI_CERRADO = {'selEstado', 'liquidacion_id', 'linea_presupuesto_id'}


class Movimiento(models.Model):
    _name = 'upoferia.movimiento'
    _description = 'Movimiento de tesorería'
    _rec_name = 'sReferencia'
    _order = 'dFecha desc, sReferencia desc'

    sReferencia = fields.Char(string="Referencia", required=True, help="Identificador único del movimiento",
                              default=lambda self: self._default_referencia())
    dFecha = fields.Date(string="Fecha", required=True, default=fields.Date.context_today)
    fImporte = fields.Float(string="Importe", required=True, digits=(10, 2))
    selEstado = fields.Selection([('borrador', 'Borrador'),
                               ('confirmado', 'Confirmado'),
                               ('anulado', 'Anulado'),],
                              'Estado', default='borrador')
    selTipo = fields.Selection([('cuota_socio', 'Cuota de socio'),
                             ('consumo_barra', 'Consumo en barra'),
                             ('liquidacion_cuenta', 'Liquidación de cuenta'),
                             ('nomina', 'Nómina'),
                             ('gasto_adelantado', 'Gasto adelantado'),
                             ('pago_proveedor', 'Pago a proveedor'),
                             ('cobro_cliente', 'Cobro a cliente'),],
                            'Tipo', required=True)
    sPeriodo = fields.Char(string="Periodo")
    sConcepto = fields.Char(string="Concepto")
    # Campos calculados
    selNaturaleza = fields.Selection([('ingreso', 'Ingreso'), ('gasto', 'Gasto')], string="Naturaleza",
                                     compute='_compute_naturaleza', store=True)
    fImporteFirmado = fields.Float(string="Importe con signo", digits=(10, 2), compute='_compute_naturaleza', store=True,
                                   help="Positivo si es un ingreso y negativo si es un gasto")
    fComision = fields.Float(string="Comisión", digits=(10, 2), compute='_compute_comision', store=True)
    fImporteNeto = fields.Float(string="Importe neto", digits=(10, 2), compute='_compute_comision', store=True)
    iNumLiquidados = fields.Integer(string="Nº de movimientos liquidados", compute='_compute_num_liquidados')
    # Relaciones
    cuota_id = fields.Many2one('upoferia.cuota', string="Cuota")
    ticket_id = fields.Many2one('upoferia.ticket', string="Ticket")
    linea_presupuesto_id = fields.Many2one('upoferia.linea_presupuesto', string="Línea de presupuesto")
    metodo_pago_id = fields.Many2one('upoferia.metodo_pago', string="Método de pago", required=True)
    cuenta_bancaria_id = fields.Many2one('upoferia.cuenta_bancaria', string="Cuenta bancaria")
    caja_id = fields.Many2one('upoferia.caja', string="Caja")
    categoria_economica_id = fields.Many2one('upoferia.categoria_economica', string="Categoría económica")
    liquidacion_id = fields.Many2one('upoferia.movimiento', string="Liquidación",
                                     help="Movimiento de liquidación de cuenta en el que se incluye este movimiento")
    movimiento_liquidado_ids = fields.One2many('upoferia.movimiento', 'liquidacion_id', string="Movimientos liquidados")
    # Relaciones con modelos de otro grupo
    socio_id = fields.Many2one('upoferia.socios.socio', string="Socio")  # SOCIO (dni_socio)
    # PENDIENTE DE MERGE (Pablo, Compras): descomentar cuando exista el modelo de transacción
    # transaccion_id = fields.Many2one('upoferia.transaccion', string="Transacción")  # TRANSACCION (id_transaccion)
    empleado_id = fields.Many2one('upoferia.rrhh.empleado', string="Empleado")  # EMPLEADO (dni_empleado)
    # FICHAJE (referencia_nomina): pendiente de que upoferia.turnos.fichaje tenga un Many2one nomina_id
    # hacia upoferia.movimiento; hoy solo tiene referencia_nomina (Char) y el One2many rompería la instalación.
    # PENDIENTE DE MERGE: descomentar cuando upoferia.turnos.fichaje tenga el campo nomina_id
    # fichaje_ids = fields.One2many('upoferia.turnos.fichaje', 'nomina_id', string="Fichajes retribuidos")

    _sql_constraints = [
        ('referencia_unique', 'UNIQUE("sReferencia")', 'Ya existe un movimiento con esa referencia.'),
    ]

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    @api.constrains('sReferencia')
    def _check_referencia(self):
        for record in self:
            if not record.sReferencia.strip():
                raise models.ValidationError('La referencia del movimiento no puede estar vacía.')

    @api.constrains('fImporte')
    def _check_importe(self):
        for record in self:
            if record.fImporte <= 0:
                raise models.ValidationError('El importe debe ser mayor que 0; si es ingreso o gasto lo indica el tipo '
                                      'de movimiento.')

    @api.constrains('ticket_id')
    def _check_ticket(self):
        for record in self.filtered('ticket_id'):
            if self.search_count([('ticket_id', '=', record.ticket_id.id), ('id', '!=', record.id),
                                  ('selEstado', '!=', 'anulado')]):
                raise models.ValidationError('Ese ticket ya está asociado a otro movimiento.')

    @api.constrains('selTipo', 'sPeriodo')
    def _check_periodo(self):
        for record in self:
            if record.selTipo in TIPOS_CON_PERIODO and not (record.sPeriodo or '').strip():
                raise models.ValidationError('Los movimientos de tipo «%s» deben indicar el periodo que cubren.'
                                      % dict(self._fields['selTipo'].selection).get(record.selTipo))

    @api.constrains('selTipo', 'sConcepto')
    def _check_concepto(self):
        for record in self:
            if record.selTipo == 'gasto_adelantado' and not (record.sConcepto or '').strip():
                raise models.ValidationError('Un gasto adelantado debe indicar en el concepto en qué se ha gastado el dinero.')

    @api.constrains('selEstado', 'dFecha')
    def _check_fecha_confirmado(self):
        for record in self:
            if record.selEstado == 'confirmado' and record.dFecha > fields.Date.context_today(record):
                raise models.ValidationError('No se puede confirmar un movimiento con fecha futura (%s).' % record.dFecha)

    @api.constrains('caja_id', 'cuenta_bancaria_id')
    def _check_caja_o_cuenta(self):
        for record in self:
            if record.caja_id and record.cuenta_bancaria_id:
                raise models.ValidationError('Un movimiento se hace en efectivo (caja) o por banco (cuenta bancaria), '
                                      'no en los dos a la vez.')

    @api.constrains('metodo_pago_id', 'caja_id', 'cuenta_bancaria_id')
    def _check_origen_activo(self):
        for record in self:
            if record.metodo_pago_id and not record.metodo_pago_id.bActivo:
                raise models.ValidationError('El método de pago «%s» está desactivado.' % record.metodo_pago_id.sNombre)
            if record.caja_id and not record.caja_id.bActiva:
                raise models.ValidationError('La caja «%s» está desactivada.' % record.caja_id.sNombre)
            if record.cuenta_bancaria_id and not record.cuenta_bancaria_id.bActiva:
                raise models.ValidationError('La cuenta bancaria «%s» está desactivada.' % record.cuenta_bancaria_id.sIban)

    @api.constrains('selTipo', 'cuota_id', 'ticket_id')
    def _check_relacion_tipo(self):
        for record in self:
            if record.selTipo == 'cuota_socio' and not record.cuota_id:
                raise models.ValidationError('Un movimiento de tipo «Cuota de socio» debe indicar la cuota que se paga.')
            if record.selTipo == 'consumo_barra' and not record.ticket_id:
                raise models.ValidationError('Un movimiento de tipo «Consumo en barra» debe indicar el ticket que se cobra.')

    @api.constrains('selTipo', 'categoria_economica_id', 'linea_presupuesto_id')
    def _check_naturaleza_coherente(self):
        for record in self:
            if record.categoria_economica_id and record.categoria_economica_id.selTipo != record.selNaturaleza:
                raise models.ValidationError('La categoría «%s» es de %s y el movimiento es un %s.'
                                      % (record.categoria_economica_id.sNombre,
                                         record.categoria_economica_id.selTipo, record.selNaturaleza))
            if record.linea_presupuesto_id and record.linea_presupuesto_id.selTipo != record.selNaturaleza:
                raise models.ValidationError('La línea de presupuesto «%s» es de %s y el movimiento es un %s.'
                                      % (record.linea_presupuesto_id.sConcepto,
                                         record.linea_presupuesto_id.selTipo, record.selNaturaleza))

    @api.constrains('linea_presupuesto_id')
    def _check_presupuesto_aprobado(self):
        for record in self.filtered('linea_presupuesto_id'):
            if record.linea_presupuesto_id.presupuesto_id.selEstado != 'aprobado':
                raise models.ValidationError('Solo se pueden imputar movimientos a presupuestos aprobados.')

    @api.constrains('liquidacion_id')
    def _check_liquidacion(self):
        for record in self.filtered('liquidacion_id'):
            if record.liquidacion_id == record:
                raise models.ValidationError('Un movimiento no puede liquidarse a sí mismo.')
            if record.liquidacion_id.selTipo != 'liquidacion_cuenta':
                raise models.ValidationError('Solo se puede incluir en movimientos de tipo «Liquidación de cuenta».')
            if record.selTipo == 'liquidacion_cuenta':
                raise models.ValidationError('Una liquidación no puede incluirse dentro de otra liquidación.')

    @api.constrains('cuota_id', 'fImporte', 'selEstado')
    def _check_pago_cuota(self):
        for record in self.filtered(lambda r: r.cuota_id and r.selEstado == 'confirmado'):
            pagado = sum(record.cuota_id.movimiento_ids.filtered(lambda m: m.selEstado == 'confirmado').mapped('fImporte'))
            if pagado > record.cuota_id.fImporteFinal + 0.005:
                raise models.ValidationError('Con este pago la cuota «%s» quedaría pagada de más (%.2f € de %.2f €).'
                                      % (record.cuota_id.sReferencia, pagado, record.cuota_id.fImporteFinal))

    # ------------------------------------------------------------------
    # Reglas de negocio
    # ------------------------------------------------------------------
    def _default_referencia(self):
        """Propone la siguiente referencia libre del año: MOV-2026-001, MOV-2026-002..."""
        anio = fields.Date.context_today(self).year
        numero = self.search_count([('sReferencia', '=like', 'MOV-%s-%%' % anio)]) + 1
        while self.search_count([('sReferencia', '=', 'MOV-%s-%03d' % (anio, numero))]):
            numero += 1
        return 'MOV-%s-%03d' % (anio, numero)

    @api.depends('selTipo', 'fImporte')
    def _compute_naturaleza(self):
        for record in self:
            record.selNaturaleza = NATURALEZA_POR_TIPO.get(record.selTipo)
            signo = -1 if record.selNaturaleza == 'gasto' else 1
            record.fImporteFirmado = signo * record.fImporte

    @api.depends('fImporte', 'metodo_pago_id.fComisionPorcentaje')
    def _compute_comision(self):
        for record in self:
            record.fComision = round(record.fImporte * record.metodo_pago_id.fComisionPorcentaje / 100, 2)
            record.fImporteNeto = record.fImporte - record.fComision

    @api.depends('movimiento_liquidado_ids')
    def _compute_num_liquidados(self):
        for record in self:
            record.iNumLiquidados = len(record.movimiento_liquidado_ids)

    def btn_confirmar(self):
        for record in self:
            if record.selEstado != 'borrador':
                raise models.ValidationError('Solo se pueden confirmar movimientos en borrador.')
            record.update({'selEstado': 'confirmado'})

    def btn_anular(self):
        for record in self:
            if record.selEstado == 'anulado':
                raise models.ValidationError('El movimiento %s ya está anulado.' % record.sReferencia)
            # Los movimientos que estaban dentro de esta liquidación quedan libres otra vez
            # (write y no update: puede haber varios registros y update solo admite uno)
            record.movimiento_liquidado_ids.write({'liquidacion_id': False})
            record.update({'selEstado': 'anulado'})

    def btn_cargar_importe(self):
        """Rellena el importe y el concepto a partir de lo que se paga: la cuota, el ticket o lo liquidado."""
        for record in self:
            if record.selEstado != 'borrador':
                raise models.ValidationError('Solo se puede recalcular el importe de un movimiento en borrador.')
            if record.cuota_id:
                record.update({'fImporte': record.cuota_id.fImportePendiente,
                               'selTipo': 'cuota_socio',
                               'sConcepto': 'Pago de la cuota %s' % record.cuota_id.sReferencia})
            elif record.ticket_id:
                record.update({'fImporte': record.ticket_id.fTotal,
                               'selTipo': 'consumo_barra',
                               'sConcepto': 'Cobro del ticket %s' % record.ticket_id.sReferencia})
            elif record.movimiento_liquidado_ids:
                record.update({'fImporte': sum(record.movimiento_liquidado_ids.mapped('fImporte')),
                               'sConcepto': 'Liquidación de %s movimientos' % len(record.movimiento_liquidado_ids)})
            else:
                raise models.ValidationError('Indica una cuota, un ticket o los movimientos que se liquidan.')

    def write(self, vals):
        for record in self:
            if record.selEstado == 'anulado' and vals.get('selEstado', 'anulado') != 'anulado':
                raise models.ValidationError('El movimiento %s está anulado y no puede reactivarse. '
                                      'Crea un movimiento nuevo.' % record.sReferencia)
            if record.selEstado in ('confirmado', 'anulado') and set(vals) - CAMPOS_EDITABLES_SI_CERRADO:
                raise models.ValidationError('El movimiento %s ya está %s y no se puede modificar.'
                                      % (record.sReferencia, record.selEstado))
        return super().write(vals)

    def unlink(self):
        if self.filtered(lambda r: r.selEstado == 'confirmado'):
            raise models.ValidationError('No se pueden borrar movimientos confirmados; anúlalos en su lugar.')
        return super().unlink()

    @api.onchange('fImporte')
    def onchange_importe(self):
        if self.fImporte < 0:
            self.update({'fImporte': abs(self.fImporte)})
            return {
                'warning': {
                    'title': 'Importe negativo',
                    'message': 'El importe se guarda siempre en positivo; si es ingreso o gasto lo indica el tipo.'
                }
            }

    @api.onchange('selTipo')
    def onchange_tipo(self):
        if self.selTipo not in TIPOS_CON_PERIODO and self.sPeriodo:
            self.update({'sPeriodo': False})
        if self.categoria_economica_id and self.categoria_economica_id.selTipo != NATURALEZA_POR_TIPO.get(self.selTipo):
            self.update({'categoria_economica_id': False})
        if self.selTipo in TIPOS_CON_PERIODO and not self.sPeriodo:
            return {
                'warning': {
                    'title': 'Falta el periodo',
                    'message': 'Este tipo de movimiento necesita el periodo que cubre (por ejemplo, «Abril 2026»).'
                }
            }
