# Autor: Juanjo (Personal - RRHH y Turnos)
from odoo import models, fields, api

# Propuesta de cálculo para TA-20 (pendiente de validar por el equipo): días de salario por año trabajado
DIAS_INDEMNIZACION = {'procedente': 0, 'improcedente': 33, 'objetivo': 20, 'mutuo_acuerdo': 0, 'fin_contrato': 12}
HORAS_JORNADA = 8


class Despido(models.Model):

    _name = 'upoferia.rrhh.despido'
    _description = 'Despido de un contrato laboral'
    _rec_names_search = ['empleado_id']
    _order = 'dFechaDespido desc'

    sMotivo = fields.Text(string="Motivo")
    dFechaDespido = fields.Date(string="Fecha del despido", default=fields.Date.context_today)
    sTipoDespido = fields.Selection([('procedente', 'Procedente'),
                                     ('improcedente', 'Improcedente'),
                                     ('objetivo', 'Objetivo'),
                                     ('mutuo_acuerdo', 'Mutuo acuerdo'),
                                     ('fin_contrato', 'Fin de contrato'),],
                                    'Tipo de despido')

    # Relaciones (clave heredada del contrato: empleado + fecha de inicio del contrato)
    contrato_laboral_id = fields.Many2one('upoferia.rrhh.contrato_laboral', string="Contrato laboral", required=True, ondelete='cascade')
    empleado_id = fields.Many2one('upoferia.rrhh.empleado', string="Empleado", related='contrato_laboral_id.empleado_id', store=True)
    dFechaInicioContratoLaboral = fields.Date(string="Inicio del contrato", related='contrato_laboral_id.dFechaInicio', store=True)
    dFechaFinContratoOriginal = fields.Date(string="Fin previsto del contrato", readonly=True, copy=False,
                                              help="Fecha de fin que tenía el contrato antes del despido; "
                                                   "se restaura si se elimina el despido")

    # Calculados
    fIndemnizacion = fields.Float(string="Indemnización", digits=(10, 2), compute='_compute_indemnizacion',
                                 help="Cálculo provisional (TA-20): precio/hora × jornada × días por año × años trabajados")

    _sql_constraints = [
        ('contrato_unique', 'UNIQUE(contrato_laboral_id)', 'Ese contrato ya tiene un despido registrado (RN-67).'),
    ]

    @api.depends('empleado_id.sNombre', 'dFechaDespido')
    def _compute_display_name(self):
        for record in self:
            record.display_name = 'Despido de %s (%s)' % (record.empleado_id.sNombre or '?', record.dFechaDespido or 's/f')

    @api.depends('contrato_laboral_id.fPrecioHora', 'dFechaInicioContratoLaboral', 'dFechaDespido', 'sTipoDespido')
    def _compute_indemnizacion(self):
        for record in self:
            if not (record.contrato_laboral_id and record.dFechaDespido and record.sTipoDespido and record.dFechaInicioContratoLaboral):
                record.fIndemnizacion = 0.0
                continue
            anios = max((record.dFechaDespido - record.dFechaInicioContratoLaboral).days, 0) / 365.0
            salario_diario = record.contrato_laboral_id.fPrecioHora * HORAS_JORNADA
            record.fIndemnizacion = round(salario_diario * DIAS_INDEMNIZACION.get(record.sTipoDespido, 0) * anios, 2)

    # Validaciones
    @api.constrains('dFechaDespido', 'contrato_laboral_id')
    def _check_fecha_despido(self):
        for record in self:
            inicio = record.dFechaInicioContratoLaboral
            if record.dFechaDespido and inicio and record.dFechaDespido < inicio:
                raise models.ValidationError('La fecha del despido (%s) no puede ser anterior al inicio del contrato (%s).'
                                      % (record.dFechaDespido, inicio))

    @api.constrains('dFechaDespido')
    def _check_fecha_no_futura(self):
        hoy = fields.Date.context_today(self)
        for record in self:
            if record.dFechaDespido and record.dFechaDespido > hoy:
                raise models.ValidationError('La fecha del despido no puede ser futura.')

    @api.constrains('sMotivo', 'sTipoDespido')
    def _check_motivo(self):
        for record in self:
            if record.sTipoDespido in ('procedente', 'improcedente', 'objetivo') and not (record.sMotivo or '').strip():
                raise models.ValidationError('Un despido de tipo «%s» debe indicar el motivo.'
                                      % dict(self._fields['sTipoDespido'].selection).get(record.sTipoDespido))

    @api.constrains('contrato_laboral_id', 'dFechaDespido')
    def _check_contrato_vigente(self):
        for record in self:
            # Se compara con el fin ORIGINAL: el despido ya ha modificado contrato.dFechaFin
            fin = record.dFechaFinContratoOriginal
            if fin and record.dFechaDespido and record.dFechaDespido > fin:
                raise models.ValidationError('El contrato ya había terminado el %s; no se puede despedir después.' % fin)

    @api.constrains('sTipoDespido', 'dFechaDespido')
    def _check_tipo_obligatorio(self):
        for record in self:
            if record.dFechaDespido and not record.sTipoDespido:
                raise models.ValidationError('Indica el tipo de despido.')

    @api.onchange('sTipoDespido')
    def onchange_tipo_despido(self):
        if self.sTipoDespido == 'improcedente':
            return {
                'warning': {
                    'title': 'Despido improcedente',
                    'message': 'Este tipo conlleva indemnización; revisa el importe calculado.'
                }
            }

    @api.onchange('dFechaDespido', 'contrato_laboral_id')
    def onchange_fecha(self):
        inicio = self.contrato_laboral_id.dFechaInicio
        if self.dFechaDespido and inicio and self.dFechaDespido < inicio:
            self.dFechaDespido = fields.Date.context_today(self)
            return {
                'warning': {'title': 'Fecha incorrecta', 'message': 'El despido no puede ser anterior al inicio del contrato.'}
            }

    # Reglas de negocio (capa ORM): el despido cierra el contrato
    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'sTipoDespido' in fields_list:
            res.setdefault('sTipoDespido', 'procedente')
        return res

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('contrato_laboral_id'):
                contrato = self.env['upoferia.rrhh.contrato_laboral'].browse(vals['contrato_laboral_id'])
                vals['dFechaFinContratoOriginal'] = contrato.dFechaFin
        records = super().create(vals_list)
        records._aplicar_fin_contrato()
        return records

    def _aplicar_fin_contrato(self):
        """El contrato termina en la fecha del despido (o en su fin original si no hay fecha)."""
        for record in self:
            record.contrato_laboral_id.dFechaFin = record.dFechaDespido or record.dFechaFinContratoOriginal

    def write(self, vals):
        if 'contrato_laboral_id' in vals:
            raise models.UserError('No se puede cambiar el contrato de un despido.')
        res = super().write(vals)
        if 'dFechaDespido' in vals:
            self._aplicar_fin_contrato()
        return res

    def unlink(self):
        for record in self:
            if record.dFechaDespido and record.dFechaDespido < fields.Date.context_today(self) and not self.env.su:
                raise models.UserError('No se puede eliminar un despido ya efectivo (%s).' % record.display_name)
        # Se restaura la fecha de fin que tenía el contrato antes del despido
        for record in self:
            record.contrato_laboral_id.dFechaFin = record.dFechaFinContratoOriginal
        return super().unlink()

    def copy(self, default=None):
        raise models.UserError('No se puede duplicar un despido: cada contrato tiene como máximo uno (RN-67).')