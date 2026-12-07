# Autor: Juanjo (Personal - RRHH y Turnos)
from odoo import models, fields, api

DIAS_SEMANA = [('0', 'Lunes'), ('1', 'Martes'), ('2', 'Miércoles'), ('3', 'Jueves'),
               ('4', 'Viernes'), ('5', 'Sábado'), ('6', 'Domingo')]


class Disponibilidad(models.Model):

    _name = 'upoferia.rrhh.disponibilidad'
    _description = 'Franja semanal de disponibilidad de un empleado'
    _rec_names_search = ['empleado_id']
    _order = 'empleado_id, sDiaSemana, fHoraInicio'

    sDiaSemana = fields.Selection(DIAS_SEMANA, 'Día de la semana', required=True)
    dFechaFin = fields.Date(string="Fecha de fin", required=True, help="Fecha hasta la que es válida esta franja")
    fHoraInicio = fields.Float(string="Hora de inicio", default=8.0, help="Hora en formato decimal (8.5 = 08:30)")

    # Relaciones
    empleado_id = fields.Many2one('upoferia.rrhh.empleado', string="Empleado", required=True, ondelete='cascade')

    _sql_constraints = [
        ('natural_unique', 'UNIQUE(empleado_id, "sDiaSemana", "dFechaFin")',
         'Ese empleado ya tiene una franja ese día de la semana con esa fecha de fin.'),
        ('hora_inicio_rango', 'CHECK("fHoraInicio" IS NULL OR ("fHoraInicio" >= 0 AND "fHoraInicio" < 24))',
         'La hora de inicio debe estar entre 00:00 y 23:59.'),
    ]

    @api.depends('empleado_id.sNombre', 'sDiaSemana', 'fHoraInicio')
    def _compute_display_name(self):
        dias = dict(DIAS_SEMANA)
        for record in self:
            record.display_name = '%s – %s desde las %02d:%02d' % (
                record.empleado_id.sNombre or '?', dias.get(record.sDiaSemana, '?'),
                int(record.fHoraInicio), round((record.fHoraInicio % 1) * 60))

    # Validaciones
    @api.constrains('dFechaFin')
    def _check_fecha_fin(self):
        hoy = fields.Date.context_today(self)
        for record in self:
            if record.dFechaFin < hoy and not self.env.context.get('importando_historico'):
                raise models.ValidationError('La franja no puede terminar en el pasado (%s).' % record.dFechaFin)

    @api.constrains('fHoraInicio')
    def _check_hora_cuartos(self):
        for record in self:
            if round(record.fHoraInicio * 60) % 15:
                raise models.ValidationError('La hora de inicio debe ser múltiplo de 15 minutos.')

    @api.constrains('empleado_id')
    def _check_empleado_activo(self):
        for record in self:
            if not record.empleado_id.bActivo:
                raise models.ValidationError('No se puede registrar disponibilidad a un empleado de baja (%s).' % record.empleado_id.sNombre)

    @api.onchange('fHoraInicio')
    def onchange_hora_inicio(self):
        if self.fHoraInicio and (self.fHoraInicio < 0 or self.fHoraInicio >= 24):
            self.fHoraInicio = 8.0
            return {
                'warning': {'title': 'Hora incorrecta', 'message': 'La hora debe estar entre 00:00 y 23:59; se ha puesto 08:00.'}
            }

    # Reglas de negocio (capa ORM)
    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'dFechaFin' in fields_list and not res.get('dFechaFin'):
            res['dFechaFin'] = fields.Date.context_today(self).replace(month=12, day=31)
        return res

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('fHoraInicio') is not None:
                vals['fHoraInicio'] = round(vals['fHoraInicio'] * 4) / 4  # redondeo a cuartos de hora
        return super().create(vals_list)

    def write(self, vals):
        if 'empleado_id' in vals:
            raise models.UserError('No se puede mover una franja a otro empleado; crea una nueva.')
        if vals.get('fHoraInicio') is not None:
            vals['fHoraInicio'] = round(vals['fHoraInicio'] * 4) / 4
        return super().write(vals)

    def unlink(self):
        if not self.env.context.get('force_unlink'):
            # Se comprueba por empleado y con todo el conjunto a borrar, para que no se puedan borrar todas de golpe
            for empleado in self.mapped('empleado_id'):
                if not (empleado.disponibilidad_ids - self):
                    raise models.ValidationError('%s debe conservar al menos una franja de disponibilidad (RN-66).' % empleado.sNombre)
        return super().unlink()

    def copy_data(self, default=None):
        vals_list = super().copy_data(default=default)
        if 'sDiaSemana' not in (default or {}):
            for record, vals in zip(self, vals_list):
                vals['sDiaSemana'] = str((int(record.sDiaSemana) + 1) % 7)
        return vals_list