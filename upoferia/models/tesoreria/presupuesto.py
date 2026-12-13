from odoo import models, fields, api
from datetime import date


class Presupuesto(models.Model):
    _name = 'upoferia.presupuesto'
    _description = 'Presupuesto anual'
    _rec_name = 'sNombre'
    _order = 'iEjercicio desc'

    iEjercicio = fields.Integer(string="Ejercicio", required=True, help="Identificador único del presupuesto (un presupuesto por año)")
    sNombre = fields.Char(string="Nombre", required=True)
    dFechaInicio = fields.Date(string="Fecha de inicio", required=True)
    dFechaFin = fields.Date(string="Fecha de fin", required=True)
    selEstado = fields.Selection([('borrador', 'Borrador'),
                               ('aprobado', 'Aprobado'),
                               ('cerrado', 'Cerrado'),],
                              'Estado', default='borrador')
    # Campos calculados
    fIngresosPrevistos = fields.Float(string="Ingresos previstos", digits=(10, 2), compute='_compute_previstos', store=True)
    fGastosPrevistos = fields.Float(string="Gastos previstos", digits=(10, 2), compute='_compute_previstos', store=True)
    fSaldoPrevisto = fields.Float(string="Saldo previsto", digits=(10, 2), compute='_compute_previstos', store=True)
    fIngresosReales = fields.Float(string="Ingresos reales", digits=(10, 2), compute='_compute_reales', store=True)
    fGastosReales = fields.Float(string="Gastos reales", digits=(10, 2), compute='_compute_reales', store=True)
    fSaldoReal = fields.Float(string="Saldo real", digits=(10, 2), compute='_compute_reales', store=True)
    fPorcentajeEjecucion = fields.Float(string="Ejecución del gasto (%)", digits=(5, 2), compute='_compute_ejecucion', store=True)
    iNumLineasExcedidas = fields.Integer(string="Líneas de gasto excedidas", compute='_compute_ejecucion', store=True)
    # Relaciones
    linea_ids = fields.One2many('upoferia.linea_presupuesto', 'presupuesto_id', string="Líneas de presupuesto")

    _sql_constraints = [
        ('ejercicio_unique', 'UNIQUE("iEjercicio")', 'Ya existe un presupuesto para ese ejercicio.'),
    ]

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    @api.constrains('sNombre')
    def _check_nombre(self):
        for record in self:
            if not record.sNombre.strip():
                raise models.ValidationError('El nombre del presupuesto no puede estar vacío.')

    @api.constrains('iEjercicio')
    def _check_ejercicio(self):
        for record in self:
            if not (2000 <= record.iEjercicio <= 2100):
                raise models.ValidationError('El ejercicio debe ser un año válido (2000-2100).')

    @api.constrains('dFechaInicio', 'dFechaFin')
    def _check_fechas(self):
        for record in self:
            if record.dFechaFin < record.dFechaInicio:
                raise models.ValidationError('La fecha de fin no puede ser anterior a la de inicio.')

    @api.constrains('iEjercicio', 'dFechaInicio', 'dFechaFin')
    def _check_periodo_ejercicio(self):
        for record in self:
            if not (record.dFechaInicio.year <= record.iEjercicio <= record.dFechaFin.year):
                raise models.ValidationError('El periodo del presupuesto (%s – %s) no incluye el ejercicio %s.'
                                      % (record.dFechaInicio, record.dFechaFin, record.iEjercicio))

    @api.constrains('dFechaInicio', 'dFechaFin')
    def _check_solapamiento(self):
        for record in self:
            otro = self.search([('id', '!=', record.id),
                                ('dFechaInicio', '<=', record.dFechaFin),
                                ('dFechaFin', '>=', record.dFechaInicio)], limit=1)
            if otro:
                raise models.ValidationError('Las fechas se solapan con el presupuesto «%s».' % otro.sNombre)

    @api.constrains('selEstado', 'linea_ids')
    def _check_lineas_al_aprobar(self):
        for record in self.filtered(lambda r: r.selEstado != 'borrador'):
            if not record.linea_ids:
                raise models.ValidationError('No se puede aprobar un presupuesto sin líneas.')
            if record.fGastosPrevistos > record.fIngresosPrevistos + 0.005:
                raise models.ValidationError('El presupuesto no está equilibrado: los gastos previstos (%.2f €) '
                                      'superan a los ingresos previstos (%.2f €).'
                                      % (record.fGastosPrevistos, record.fIngresosPrevistos))

    # ------------------------------------------------------------------
    # Reglas de negocio
    # ------------------------------------------------------------------
    @api.depends('linea_ids.selTipo', 'linea_ids.fImportePrevisto')
    def _compute_previstos(self):
        for record in self:
            record.fIngresosPrevistos = sum(record.linea_ids.filtered(lambda l: l.selTipo == 'ingreso').mapped('fImportePrevisto'))
            record.fGastosPrevistos = sum(record.linea_ids.filtered(lambda l: l.selTipo == 'gasto').mapped('fImportePrevisto'))
            record.fSaldoPrevisto = record.fIngresosPrevistos - record.fGastosPrevistos

    @api.depends('linea_ids.selTipo', 'linea_ids.fImporteRealizado')
    def _compute_reales(self):
        for record in self:
            record.fIngresosReales = sum(record.linea_ids.filtered(lambda l: l.selTipo == 'ingreso').mapped('fImporteRealizado'))
            record.fGastosReales = sum(record.linea_ids.filtered(lambda l: l.selTipo == 'gasto').mapped('fImporteRealizado'))
            record.fSaldoReal = record.fIngresosReales - record.fGastosReales

    @api.depends('fGastosPrevistos', 'fGastosReales', 'linea_ids.bExcedida')
    def _compute_ejecucion(self):
        for record in self:
            record.fPorcentajeEjecucion = (record.fGastosReales / record.fGastosPrevistos * 100
                                           if record.fGastosPrevistos else 0.0)
            record.iNumLineasExcedidas = len(record.linea_ids.filtered('bExcedida'))

    def get_movimientos_sin_imputar(self):
        """Movimientos confirmados del periodo del presupuesto que no están imputados a ninguna línea.
        Lo usa el informe de ejecución (reports/tesoreria/presupuesto_report.xml)."""
        self.ensure_one()
        return self.env['upoferia.movimiento'].search([
            ('selEstado', '=', 'confirmado'),
            ('linea_presupuesto_id', '=', False),
            ('dFecha', '>=', self.dFechaInicio),
            ('dFecha', '<=', self.dFechaFin),
        ])

    def btn_aprobar(self):
        for record in self:
            if record.selEstado != 'borrador':
                raise models.ValidationError('Solo se puede aprobar un presupuesto en borrador.')
            record.update({'selEstado': 'aprobado'})

    def btn_volver_borrador(self):
        for record in self:
            if record.selEstado != 'aprobado':
                raise models.ValidationError('Solo un presupuesto aprobado puede volver a borrador.')
            if record.linea_ids.mapped('movimiento_ids'):
                raise models.ValidationError('El presupuesto ya tiene movimientos imputados y no puede volver a borrador.')
            record.update({'selEstado': 'borrador'})

    def btn_cerrar(self):
        for record in self:
            if record.selEstado != 'aprobado':
                raise models.ValidationError('Solo se puede cerrar un presupuesto aprobado.')
            record.update({'selEstado': 'cerrado'})

    def btn_crear_siguiente(self):
        """Crea el presupuesto del año siguiente copiando las líneas con su importe previsto."""
        self.ensure_one()
        siguiente = self.iEjercicio + 1
        if self.search_count([('iEjercicio', '=', siguiente)]):
            raise models.ValidationError('Ya existe el presupuesto del ejercicio %s.' % siguiente)
        nuevo = self.create({
            'iEjercicio': siguiente,
            'sNombre': 'Presupuesto %s' % siguiente,
            'dFechaInicio': date(siguiente, 1, 1),
            'dFechaFin': date(siguiente, 12, 31),
            'linea_ids': [(0, 0, {'sConcepto': linea.sConcepto,
                                  'selTipo': linea.selTipo,
                                  'fImportePrevisto': linea.fImportePrevisto,
                                  'categoria_economica_id': linea.categoria_economica_id.id})
                          for linea in self.linea_ids],
        })
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'upoferia.presupuesto',
            'res_id': nuevo.id,
            'view_mode': 'form',
            'target': 'current',
        }

    def write(self, vals):
        for record in self:
            if record.selEstado == 'cerrado' and vals.get('selEstado', 'cerrado') != 'cerrado':
                raise models.ValidationError('El presupuesto %s está cerrado y no puede reabrirse.' % record.sNombre)
            if record.selEstado != 'borrador' and set(vals) - {'selEstado'}:
                raise models.ValidationError('El presupuesto %s ya está %s: para cambiarlo debe volver a borrador.'
                                      % (record.sNombre, record.selEstado))
        return super().write(vals)

    def unlink(self):
        if self.filtered(lambda r: r.selEstado != 'borrador'):
            raise models.ValidationError('Solo se pueden borrar presupuestos en borrador.')
        return super().unlink()

    @api.onchange('iEjercicio')
    def onchange_ejercicio(self):
        if self.iEjercicio and 2000 <= self.iEjercicio <= 2100:
            self.update({
                'dFechaInicio': self.dFechaInicio or date(self.iEjercicio, 1, 1),
                'dFechaFin': self.dFechaFin or date(self.iEjercicio, 12, 31),
                'sNombre': self.sNombre or 'Presupuesto %s' % self.iEjercicio,
            })

    @api.onchange('dFechaInicio', 'dFechaFin')
    def onchange_fechas(self):
        if self.dFechaInicio and self.dFechaFin and self.dFechaFin < self.dFechaInicio:
            self.update({'dFechaFin': date(self.dFechaInicio.year, 12, 31)})
            return {
                'warning': {
                    'title': 'Fechas incorrectas',
                    'message': 'La fecha de fin era anterior a la de inicio; se ha puesto a fin de año.'
                }
            }
