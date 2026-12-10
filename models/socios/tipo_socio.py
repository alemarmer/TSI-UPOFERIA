from odoo import models, fields, api
class TipoSocio(models.Model):
    _name = 'upoferia.socios.tipo_socio'
    _description = 'Tipo de socio'

    sName = fields.Char("Nombre", size=50, required=True)
    fMultiplicadorXP = fields.Float("Multiplicador de XP")
    fCuota = fields.Float("Cuota mensual")
    iNumBeneficiarios = fields.Integer("Número máximo de beneficiarios")
    iNumInvitaciones = fields.Integer("Número máximo de invitaciones")
    fLimiteCredito = fields.Float("Límite de crédito")
    
    socio_ids = fields.One2many('upoferia.socios.socio', 'tipo_socio_id', string="Socios")
    
    @api.constrains('fMultiplicadorXP')
    def _check_multiplicador_xp(self):
        for record in self:
            if record.fMultiplicadorXP < 0:
                raise models.ValidationError('El multiplicador de XP no puede ser negativo.')
        
    @api.constrains('fCuota')
    def _check_cuota(self):
        for record in self:
            if record.fCuota < 0:
                raise models.ValidationError('La cuota no puede ser negativa.')
        
    @api.constrains('iNumBeneficiarios')
    def _check_num_beneficiarios(self):
        for record in self:
            if record.iNumBeneficiarios < 0:
                raise models.ValidationError('El número de beneficiarios no puede ser negativo.')
        
    @api.constrains('iNumInvitaciones')
    def _check_num_invitciones(self):
        for record in self:
            if record.iNumInvitaciones < 0:
                raise models.ValidationError('El número de invitaciones no puede ser negativo.')
        
    @api.constrains('fLimiteCredito')
    def _check_limite_credito(self):
        for record in self:
            if record.fLimiteCredito < 0:
                raise models.ValidationError('El límite de crédito no puede ser negativo.')
        
    def action_print_tipo_socio(self):
            TipoSocio = self or self.search([])
            report = self.env.ref('upoferia.action_upoferia_tipo_socio_report',raise_if_not_found=False)
            if not report:
                report = self.env['ir.actions.report'].search(
                    [('report_name','=','upoferia.upoferia_tipo_socio_template')], limit=1
                )
            
            if not report:
                from odoo.exceptions import UserError
                raise UserError(
                    "No se encontró la accion del informe 'upoferia.action_upoferia_tipo_socio_report' "
                    "ni un reporte con report_name='upoferia.upoferia_tipo_socio_template'."
                )
            
            return report.report_action(TipoSocio)