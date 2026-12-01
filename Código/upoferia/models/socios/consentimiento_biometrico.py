from odoo import models, fields, api
import json

class ConsentimientoBiometrico(models.Model):
    _name = 'upoferia.socios.consentimiento_biometrico'
    _description = 'Consentimiento biométrico'

    persona_id = fields.Many2one('upoferia.socios.persona', string='Socio', required=True, ondelete='cascade')
    
    bEstado = fields.Boolean("Aprobado", default=False)
    dFechaFirma = fields.Date("Fecha de firma", default=fields.Datetime.now)
    dFechaRenovacion = fields.Date("Fecha de renovación", compute="_compute_fecha_renovacion", store=True)
    sDatosBiometricos = fields.Text(string="Datos Biométricos") # Uso text pero lo que va a almacenar es un JSON
    bTieneDatosBiometricos = fields.Boolean("Tiene datos biométricos", compute="_compute_tiene_datos_biometricos", store=False)

    @api.depends('dFechaFirma')
    def _compute_fecha_renovacion(self):
        for record in self:
            if record.dFechaFirma:
                record.dFechaRenovacion = fields.Date.add(record.dFechaFirma, years=1)
            else:
                record.dFechaRenovacion = False
            
    @api.depends('sDatosBiometricos')
    def _compute_tiene_datos_biometricos(self):
        for record in self:
            record.bTieneDatosBiometricos = bool(record.sDatosBiometricos)

    @api.constrains('dFechaFirma')
    def _check_fecha_firma(self):
        if self.dFechaFirma and self.dFechaFirma < fields.Date.today():
            raise models.ValidationError('La fecha de firma no puede ser anterior a la fecha actual.')

    @api.constrains('dFechaRenovacion')
    def _check_fecha_renovacion(self):
        if self.dFechaRenovacion and self.dFechaRenovacion < fields.Date.today():
            raise models.ValidationError('La fecha de renovación no puede ser anterior a la fecha actual.')
        
    @api.model
    def obtener_descriptores(self):
        resultado = []
        consentimientos = self.search([('bEstado', '=', True), ('sDatosBiometricos', '!=', False), ('dFechaRenovacion', '>=', fields.Date.today())])
        for c in consentimientos:
            try:
                descriptor = json.loads(c.sDatosBiometricos)
            except ValueError:
                continue
            resultado.append({
                'persona_id': c.persona_id.id,
                'sNombre': c.persona_id.sNombre,
                'descriptor': descriptor,
            })
        return resultado