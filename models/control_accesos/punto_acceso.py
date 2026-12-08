import re
from odoo import models, fields, api

class PuntoAcceso(models.Model):
    _name = 'upoferia.control_accesos.punto_acceso'
    _description = 'Punto de acceso'
    _rec_name = 'sNombre'

    sNombre = fields.Char("Nombre", required=True)
    sIpDispositivo = fields.Char("IP del dispositivo")
    sTipoDispositivo = fields.Selection(selection=[('camara', 'Cámara'), ('lector', 'Lector de tarjetas'), ('puerta', 'Puerta')], string="Tipo de dispositivo")
    zona_caseta_id = fields.Many2one('upoferia.zona_caseta', string="Zona de caseta", required=True)  # ZONA_CASETA (nombre_caseta, nombre_zona_caseta)
    caseta_id = fields.Many2one(related='zona_caseta_id.caseta_id', string="Caseta", store=True)
    
    registro_accesos_ids = fields.One2many('upoferia.control_accesos.registro_accesos', 'punto_acceso_id', string="Registros de accesos")
    
    @api.constrains('sIpDispositivo')
    def _check_ip_dispositivo(self):
        for record in self:
            if record.sIpDispositivo and re.match(r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$", record.sIpDispositivo) is None:
                raise models.ValidationError('La IP del dispositivo no es válida.')
        
    