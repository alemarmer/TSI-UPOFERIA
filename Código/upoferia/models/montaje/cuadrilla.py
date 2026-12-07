# -*- coding: utf-8 -*-

from odoo import models, fields, api

class Cuadrilla(models.Model):

    _name = 'upoferia.montaje.cuadrilla'
    _description = 'Cuadrilla de montaje'
    _rec_name = 'sNombre'

    sNombre = fields.Char(string='Nombre', required=True, help='Identificador único de la cuadrilla')
    sEspecialidad = fields.Char(string='Especialidad')
    bActiva = fields.Boolean(string='Activa', default=True)

    # Relaciones
    # Relación con RRHH (Juan): miembros de la cuadrilla
    cuadrilla_empleado_ids = fields.One2many('upoferia.montaje.cuadrilla_empleado', 'cuadrilla_id', string='Miembros')
    tarea_montaje_ids = fields.One2many('upoferia.montaje.tarea_montaje', 'cuadrilla_id', string='Tareas de montaje')
    iTareasPendientes = fields.Integer(compute='_compute_tareas_pendientes', string='Tareas pendientes')

    _sql_constraints = [
        ('nombre_unique', 'UNIQUE("sNombre")', 'Ya existe una cuadrilla con ese nombre.'),
    ]

    @api.constrains('sNombre')
    def _check_nombre(self):
        for record in self:
            if not record.sNombre.strip():
                raise models.ValidationError('El nombre de la cuadrilla no puede estar vacío.')

    @api.depends('tarea_montaje_ids.selEstado')
    def _compute_tareas_pendientes(self):
        for record in self:
            record.iTareasPendientes = self.env['upoferia.montaje.tarea_montaje'].search_count([('cuadrilla_id', '=', record.id), ('selEstado', '!=', 'hecha')])
