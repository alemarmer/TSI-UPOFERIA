# Autor: Juanjo (Personal - RRHH y Turnos)
from odoo import models, fields, api, Command
from datetime import datetime, timedelta
import pytz

TZ_FERIA = pytz.timezone('Europe/Madrid')
MAX_HORAS_DIA = 12.0


def _float_a_datetime_utc(fecha, hora):
    """Convierte una fecha y una hora decimal (8.5 = 08:30) en un datetime UTC naive, tomando la hora como de Madrid."""
    local = TZ_FERIA.localize(datetime.combine(fecha, datetime.min.time()) + timedelta(hours=hora))
    return local.astimezone(pytz.utc).replace(tzinfo=None)


class Turno(models.Model):

    _name = 'upoferia.rrhh.turno'
    _description = 'Turno de trabajo'
    _rec_names_search = ['empleado_ids']
    _order = 'dFecha desc, fHoraInicio'

    dFecha = fields.Date(string="Fecha", required=True, default=fields.Date.context_today)
    fHoraInicio = fields.Float(string="Hora de inicio", required=True, help="Hora en formato decimal (8.5 = 08:30)")
    fHoraFin = fields.Float(string="Hora de fin", help="Hora en formato decimal (16.0 = 16:00)")

    # Relaciones
    empleado_ids = fields.Many2many('upoferia.rrhh.empleado', 'upoferia_rrhh_empleado_turno_rel', 'turno_id', 'empleado_id',
                                 string="Empleados asignados")

    # Calculados (usados por las vistas Calendar, Graph y Pivot)
    fDuracion = fields.Float(string="Duración (h)", compute='_compute_duracion', store=True)
    iNumEmpleados = fields.Integer(string="Nº de empleados", compute='_compute_num_empleados', store=True)
    dtFechaHoraInicio = fields.Datetime(string="Inicio", compute='_compute_fechas_hora', store=True)
    dtFechaHoraFin = fields.Datetime(string="Fin", compute='_compute_fechas_hora', store=True)
    sEstado = fields.Selection([('pendiente', 'Pendiente'),
                               ('en_curso', 'En curso'),
                               ('finalizado', 'Finalizado'),],
                              'Estado', compute='_compute_estado')

    _sql_constraints = [
        ('natural_unique', 'UNIQUE("dFecha", "fHoraInicio")', 'Ya existe un turno que empieza a esa hora en esa fecha.'),
        ('hora_inicio_rango', 'CHECK("fHoraInicio" >= 0 AND "fHoraInicio" < 24)', 'La hora de inicio debe estar entre 00:00 y 23:59.'),
        ('hora_fin_rango', 'CHECK("fHoraFin" IS NULL OR "fHoraFin" = 0 OR ("fHoraFin" > 0 AND "fHoraFin" <= 24))',
         'La hora de fin debe estar entre 00:00 y 24:00.'),
    ]

    @staticmethod
    def _formatea_hora(hora):
        horas, minutos = divmod(round((hora or 0.0) * 60), 60)
        return '%02d:%02d' % (horas, minutos)

    @api.depends('dFecha', 'fHoraInicio', 'fHoraFin')
    def _compute_display_name(self):
        for record in self:
            if record.dFecha:
                record.display_name = '%s  %s-%s' % (record.dFecha.strftime('%d/%m/%Y'),
                                                     self._formatea_hora(record.fHoraInicio),
                                                     self._formatea_hora(record.fHoraFin) if record.fHoraFin else '?')
            else:
                record.display_name = 'Turno nuevo'

    @api.depends('fHoraInicio', 'fHoraFin')
    def _compute_duracion(self):
        for record in self:
            record.fDuracion = max((record.fHoraFin or record.fHoraInicio) - record.fHoraInicio, 0.0)

    @api.depends('empleado_ids')
    def _compute_num_empleados(self):
        for record in self:
            record.iNumEmpleados = len(record.empleado_ids)

    @api.depends('dFecha', 'fHoraInicio', 'fHoraFin')
    def _compute_fechas_hora(self):
        for record in self:
            if record.dFecha:
                record.dtFechaHoraInicio = _float_a_datetime_utc(record.dFecha, record.fHoraInicio)
                record.dtFechaHoraFin = _float_a_datetime_utc(record.dFecha, record.fHoraFin or (record.fHoraInicio + 1.0))
            else:
                record.dtFechaHoraInicio = record.dtFechaHoraFin = False

    def _compute_estado(self):
        ahora = fields.Datetime.now()
        for record in self:
            if not record.dtFechaHoraInicio or ahora < record.dtFechaHoraInicio:
                record.sEstado = 'pendiente'
            elif ahora <= record.dtFechaHoraFin:
                record.sEstado = 'en_curso'
            else:
                record.sEstado = 'finalizado'

    # Validaciones
    @api.constrains('fHoraInicio', 'fHoraFin')
    def _check_horas(self):
        for record in self:
            if record.fHoraFin and record.fHoraFin <= record.fHoraInicio:
                raise models.ValidationError('La hora de fin (%s) debe ser posterior a la de inicio (%s). '
                                      'Para turnos de noche, crea dos turnos (uno por día).'
                                      % (self._formatea_hora(record.fHoraFin), self._formatea_hora(record.fHoraInicio)))

    @api.constrains('empleado_ids', 'dFecha', 'fHoraInicio', 'fHoraFin')
    def _check_solapamiento(self):
        for record in self:
            inicio, fin = record.fHoraInicio, record.fHoraFin or record.fHoraInicio + 1.0
            otros = self.search([('dFecha', '=', record.dFecha), ('id', '!=', record.id),
                                 ('empleado_ids', 'in', record.empleado_ids.ids)])
            for otro in otros:
                if inicio < (otro.fHoraFin or otro.fHoraInicio + 1.0) and otro.fHoraInicio < fin:
                    comunes = (record.empleado_ids & otro.empleado_ids).mapped('sNombre')
                    raise models.ValidationError('%s ya está asignado al turno %s, que se solapa con este.'
                                          % (', '.join(comunes), otro.display_name))

    @api.constrains('empleado_ids', 'dFecha')
    def _check_ausencias(self):
        for record in self.filtered('empleado_ids'):
            ausentes = self.env['upoferia.rrhh.ausencia'].search([('empleado_id', 'in', record.empleado_ids.ids),
                                                             ('sEstado', '=', 'aprobada'),
                                                             ('dFechaDesde', '<=', record.dFecha),
                                                             '|', ('dFechaHasta', '>=', record.dFecha),
                                                             '&', ('dFechaHasta', '=', False),
                                                             ('dFechaDesde', '=', record.dFecha)])
            if ausentes:
                raise models.ValidationError('Tienen una ausencia aprobada el %s: %s.'
                                      % (record.dFecha, ', '.join(ausentes.mapped('empleado_id.sNombre'))))

    @api.constrains('empleado_ids', 'dFecha', 'fHoraInicio', 'fHoraFin')
    def _check_horas_diarias(self):
        for record in self:
            for empleado in record.empleado_ids:
                turnos = self.search([('dFecha', '=', record.dFecha), ('empleado_ids', 'in', empleado.id)])
                if sum(turnos.mapped('fDuracion')) > MAX_HORAS_DIA:
                    raise models.ValidationError('%s superaría las %d horas de trabajo el %s.'
                                          % (empleado.sNombre, MAX_HORAS_DIA, record.dFecha))

    @api.constrains('empleado_ids')
    def _check_empleados_activos(self):
        for record in self:
            de_baja = record.empleado_ids.filtered(lambda e: not e.bActivo)
            if de_baja:
                raise models.ValidationError('No se puede asignar a empleados de baja: %s.' % ', '.join(de_baja.mapped('sNombre')))

    @api.onchange('fHoraInicio')
    def onchange_hora_inicio(self):
        if self.fHoraInicio and not self.fHoraFin:
            self.fHoraFin = min(self.fHoraInicio + 8.0, 24.0)

    @api.onchange('empleado_ids', 'dFecha')
    def onchange_empleados(self):
        if not self.dFecha or not self.empleado_ids:
            return
        dia = str(self.dFecha.weekday())
        sin_disponibilidad = self.empleado_ids.filtered(
            lambda e: e.disponibilidad_ids and dia not in e.disponibilidad_ids.mapped('sDiaSemana'))
        if sin_disponibilidad:
            return {
                'warning': {
                    'title': 'Fuera de disponibilidad',
                    'message': 'No han declarado disponibilidad para ese día de la semana: %s.'
                               % ', '.join(sin_disponibilidad.mapped('sNombre'))
                }
            }

    # Reglas de negocio (capa ORM)
    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'fHoraInicio' in fields_list and not res.get('fHoraInicio'):
            res['fHoraInicio'] = 12.0
            res['fHoraFin'] = 20.0
        return res

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('fHoraInicio') is not None and not vals.get('fHoraFin'):
                vals['fHoraFin'] = min(vals['fHoraInicio'] + 8.0, 24.0)
        return super().create(vals_list)

    def write(self, vals):
        hoy = fields.Date.context_today(self)
        if {'dFecha', 'fHoraInicio', 'fHoraFin'} & set(vals):
            for record in self:
                if record.dFecha < hoy:
                    raise models.UserError('No se puede modificar el horario de un turno ya pasado (%s).' % record.display_name)
        return super().write(vals)

    def unlink(self):
        hoy = fields.Date.context_today(self)
        for record in self:
            if record.dFecha < hoy and record.empleado_ids:
                raise models.UserError('No se puede eliminar el turno %s: ya ha tenido lugar y tiene empleados asignados.'
                                % record.display_name)
        return super().unlink()

    def copy_data(self, default=None):
        default = dict(default or {})
        default.setdefault('empleado_ids', [Command.clear()])
        vals_list = super().copy_data(default=default)
        if 'dFecha' not in default:
            for record, vals in zip(self, vals_list):
                vals['dFecha'] = record.dFecha + timedelta(days=1)
        return vals_list

    def action_copiar_semana_siguiente(self):
        nuevos = self.env['upoferia.rrhh.turno']
        for record in self:
            nuevos |= record.copy({'dFecha': record.dFecha + timedelta(days=7),
                                   'empleado_ids': [Command.set(record.empleado_ids.ids)]})
        return {
            'type': 'ir.actions.act_window',
            'name': 'Turnos copiados',
            'res_model': 'upoferia.rrhh.turno',
            'view_mode': 'list,form,calendar',
            'domain': [('id', 'in', nuevos.ids)],
        }