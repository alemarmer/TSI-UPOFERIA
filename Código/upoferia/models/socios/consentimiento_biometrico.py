from odoo import models, fields, api

class ConsentimientoBiometrico(models.Model):
    _name = 'upoferia.socios.consentimiento_biometrico'
    _description = 'Consentimiento biométrico'

    persona_id = fields.Many2one('upoferia.socios.persona', string='Socio', required=True, ondelete='cascade')
    
    sEstado = fields.Boolean("Aprobado", default=False)
    dFechaFirma = fields.Date("Fecha de firma", default=fields.Datetime.now)
    dFechaRenovacion = fields.Date("Fecha de renovación")
    binDatosBiometricos = fields.Binary(string="Datos Biométricos") #Dejo binary de momento, pero se este campo variará de tipo según las necesidades de la libreria usada para el reconocimiento facial.
    
    @api.constrains('dFechaFirma')
    def _check_fecha_firma(self):
        if self.dFechaFirma and self.dFechaFirma < fields.Date.today():
            raise models.ValidationError('La fecha de firma no puede ser anterior a la fecha actual.')

    @api.constrains('dFechaRenovacion')
    def _check_fecha_renovacion(self):
        if self.dFechaRenovacion and self.dFechaRenovacion < fields.Date.today():
            raise models.ValidationError('La fecha de renovación no puede ser anterior a la fecha actual.')