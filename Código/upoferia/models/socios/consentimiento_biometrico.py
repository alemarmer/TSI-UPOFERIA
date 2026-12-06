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
        for record in self:
            if record.dFechaFirma and record.dFechaFirma < fields.Date.today():
                raise models.ValidationError('La fecha de firma no puede ser anterior a la fecha actual.')

        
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
    
    def btn_revocar_consentimiento(self):
            self.write({'bEstado': False,'sDatosBiometricos': False})
    
    def btn_aprobar_consentimiento(self):
        self.write({'bEstado': True,'dFechaFirma': fields.Date.today()})
        
    def action_print_consentimiento_biometrico(self):
            consentimientos = self or self.search([])
            report = self.env.ref('upoferia.action_upoferia_consentimiento_biometrico_report',raise_if_not_found=False)
            if not report:
                report = self.env['ir.actions.report'].search(
                    [('report_name','=','upoferia.upoferia_consentimiento_biometrico_template')], limit=1
                )
            
            if not report:
                from odoo.exceptions import UserError
                raise UserError(
                    "No se encontró la accion del informe 'upoferia.action_upoferia_consentimiento_biometrico_report' "
                    "ni un reporte con report_name='upoferia.upoferia_consentimiento_biometrico_template'."
                )
            
            return report.report_action(consentimientos)