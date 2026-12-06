# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import UserError


class EspacioPublicitario(models.Model):
     _name = 'upoferia.espacio_publicitario'
     _description = 'Espacio publicitario'
     _rec_name = 'sCodigoLugar'

     sCodigoLugar = fields.Char(string="Código del lugar", required=True)
     sTipo = fields.Selection([('lona', 'Lona'),
                               ('valla', 'Valla'),
                               ('banderola', 'Banderola'),
                               ('pantalla', 'Pantalla digital'),
                               ('photocall', 'Photocall'),
                               ('suelo', 'Vinilo de suelo'),],
                               'Tipo')
     sUbicacionExacta = fields.Char(string="Ubicación exacta")
     fAltoM = fields.Float(string="Alto (m)", required=True)
     fAnchoM = fields.Float(string="Ancho (m)", required=True)
     bIluminado = fields.Boolean(string="Iluminado")

     
     exhibicion_ids = fields.One2many("upoferia.exhibicion_marca", 'espacio_publicitario_id', string="Exhibiciones")
     zona_caseta_id = fields.Many2one("upoferia.zona_caseta", string="Zona de la caseta")
     fSuperficieM2 = fields.Float(compute='_superficie', string="Superficie (m²)")

     _sql_constraints = [('espacio_publicitario_codigo_unique', 'UNIQUE ("sCodigoLugar")', 'Ya existe un espacio publicitario con ese código')]

     def action_print_espacio(self):
          self.ensure_one()
          report = self.env.ref('upoferia.action_upoferia_espacio_publicitario_report', raise_if_not_found=False)
          if not report:
               report = self.env['ir.actions.report'].search(
                    [('report_name', '=', 'upoferia.upoferia_espacio_publicitario_template')], limit=1
               )
          if not report:
               raise UserError(
                    "No se encontró la acción de informe 'upoferia.action_upoferia_espacio_publicitario_report' "
                    "ni un reporte con report_name='upoferia.upoferia_espacio_publicitario_template'."
               )
          return report.report_action(self)

     
     @api.depends('fAltoM', 'fAnchoM')
     def _superficie(self):
          for record in self:
               record.fSuperficieM2 = record.fAltoM * record.fAnchoM

     @api.constrains('fAltoM', 'fAnchoM')
     def _check_medidas(self):
          for record in self:
               if record.fAltoM <= 0 or record.fAnchoM <= 0:
                    raise models.ValidationError('El alto y el ancho deben ser mayores que 0.')
               if record.fAltoM > 30 or record.fAnchoM > 30:
                    raise models.ValidationError('El alto y el ancho no pueden superar los 30 metros.')
               if round(record.fAltoM, 2) != record.fAltoM or round(record.fAnchoM, 2) != record.fAnchoM:
                    raise models.ValidationError('El alto y el ancho solo admiten dos decimales (centímetros).')

     @api.constrains('sCodigoLugar')
     def _check_CodigoLugar(self):
          for record in self:
               if ' ' in record.sCodigoLugar or record.sCodigoLugar != record.sCodigoLugar.upper():
                    raise models.ValidationError('El código debe ir en mayúsculas y sin espacios.')

               
     @api.onchange('fAltoM')
     def onchange_alto(self):
          resultado = {}
          if self.fAltoM > 30:
               resultado = {
                    'value': {'fAltoM': 30},
                    'warning': {
                         'title': 'Valores incorrectos',
                         'message': 'El alto no puede superar los 30 metros; se ha ajustado a 30.'
                    }
               }
          elif self.fAltoM <= 0:
               resultado = {
                    'value': {'fAltoM': 1},
                    'warning': {
                         'title': 'Valores incorrectos',
                         'message': 'El alto debe ser mayor que 0; se ha ajustado a 1.'
                    }
               }
          return resultado

     @api.onchange('fAnchoM')
     def onchange_ancho(self):
          resultado = {}
          if self.fAnchoM > 30:
               resultado = {
                    'value': {'fAnchoM': 30},
                    'warning': {
                         'title': 'Valores incorrectos',
                         'message': 'El ancho no puede superar los 30 metros; se ha ajustado a 30.'
                    }
               }
          elif self.fAnchoM <= 0:
               resultado = {
                    'value': {'fAnchoM': 1},
                    'warning': {
                         'title': 'Valores incorrectos',
                         'message': 'El ancho debe ser mayor que 0; se ha ajustado a 1.'
                    }
               }
          return resultado

     