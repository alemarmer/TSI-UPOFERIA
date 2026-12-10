from odoo import models, fields, api

class RegistroAccesos(models.Model):
    _name = 'upoferia.control_accesos.registro_accesos'
    _description = 'Registro de accesos'

    name = fields.Char('Referencia', size=20, compute='_compute_name', store=True, readonly=True)

    punto_acceso_id = fields.Many2one('upoferia.control_accesos.punto_acceso', string='Punto de acceso', required=True, ondelete='cascade')
    
    dtFechaHora = fields.Datetime("Fecha y hora de acceso",default=fields.Datetime.now)
    sMetodoAcceso = fields.Selection( selection=[('facial', 'Patrón Facial'), ('qr', 'Escáner de QR'), ('manual', 'Entrada manual'),],string="Metodo de acceso")
    sTipoMovimiento = fields.Selection( selection=[('entrada', 'Entrada a la caseta'), ('salida', 'Salida de la caseta'),],string="Tipo de movimiento")
    bExitoso = fields.Boolean("Acceso correcto", default=True)
    
    persona_id = fields.Many2one('upoferia.socios.persona', string='Persona', ondelete='cascade')
    evento_puerta_id = fields.Many2one('upoferia.control_accesos.evento_puerta', string='Evento de puerta', required=True, ondelete='cascade')
    
    @api.depends('evento_puerta_id')
    def _compute_name(self):
        for record in self:
            record.name = str(record.id) if record.id else False

    def _error_con_incidencia(self, motivo, punto_acceso_id,persona_id,metodo):
            incidencia = self.env['upoferia.control_accesos.incidencia_puerta'].create({ 
                'sMotivo': motivo
            })
            self.create({
                        'punto_acceso_id': punto_acceso_id,
                        'persona_id': persona_id,
                        'evento_puerta_id': incidencia.evento_puerta_id.id,
                        'dtFechaHora': fields.Datetime.now(),
                        'sMetodoAcceso': metodo,
                        'sTipoMovimiento': False,
                        'bExitoso': False
                    })
            return {
                'ok': False,
                'message': motivo
            }
            
        
    @api.model
    def registrar_acceso_facial(self,persona_id, punto_acceso_id):
        punto_acceso = self.env['upoferia.control_accesos.punto_acceso'].browse(punto_acceso_id)
        if not punto_acceso.exists() or not punto_acceso.caseta_id:
            return {'ok': False, 'message': 'El punto de acceso no existe o no tiene caseta configurada.'}
        persona = self.env['upoferia.socios.persona'].browse(persona_id)
        if not persona.exists():
            return self._error_con_incidencia('No se encontró la persona identificada.',punto_acceso_id,False,'facial')
        tiene_rostro = False
        for consentimiento in persona.consentimiento_biometrico_ids:
            if consentimiento.bEstado and consentimiento.sDatosBiometricos:
                tiene_rostro = True
                break
        if not tiene_rostro:
            return self._error_con_incidencia('La persona no tiene consentimiento biométrico o no tiene datos biométricos.', punto_acceso_id, persona_id, 'facial')
        return self._registrar_acceso(persona, punto_acceso, 'facial')
        
    @api.model
    def registrar_acceso_qr(self, codigo, punto_acceso_id):

        punto_acceso = self.env['upoferia.control_accesos.punto_acceso'].browse(punto_acceso_id)
        if not punto_acceso.exists() or not punto_acceso.caseta_id:
            return {'ok': False, 'message': 'El punto de acceso no existe o no tiene caseta configurada.'}
        persona = self.env['upoferia.socios.persona'].search([('sCodigoPersona', '=', codigo)], limit=1)
        if not persona.exists():
            return self._error_con_incidencia('No se encontró ninguna persona con el código proporcionado.',punto_acceso_id,False,'qr')
        
        return self._registrar_acceso(persona, punto_acceso, 'qr')


    def _registrar_acceso(self, persona, punto_acceso, metodo):
        
        if not self.env['upoferia.socios.invitacion_acceso'].search([('persona_id', '=', persona.id),('dFechaValidez', '=', fields.Date.today())], limit=1).exists() and not self.env['upoferia.socios.socio'].search([('persona_id', '=', persona.id)], limit=1).exists() and not self.env['upoferia.socios.beneficiario'].search([('beneficiario_id', '=', persona.id)], limit=1).exists():
            return self._error_con_incidencia('La persona no tiene acceso a la caseta.', punto_acceso.id, persona.id, metodo)
                
        sTipoMovimiento = 'salida' if self.env['upoferia.control_accesos.registro_accesos'].search([
            ('punto_acceso_id.caseta_id', '=', punto_acceso.caseta_id.id), 
            ('persona_id', '=', persona.id),
            ('bExitoso', '=', True)],                                                    
            order='id desc', limit=1).sTipoMovimiento == 'entrada' else 'entrada'
        
        aforo = self.env['upoferia.control_accesos.control_aforo'].search([
            ('evento_puerta_id.registro_accesos_ids.punto_acceso_id.caseta_id', '=', punto_acceso.caseta_id.id)], order='id desc', limit=1)
        if not aforo.exists():
            return self._error_con_incidencia('No se pueden registrar accesos. No hay registros de aforo para esta caseta.', punto_acceso.id, persona.id, metodo)
        
        if aforo.iAforoActual >= aforo.iAforoMaximo and sTipoMovimiento == 'entrada':
            return self._error_con_incidencia('No se puede registrar la entrada. El aforo máximo de la caseta ha sido alcanzado.', punto_acceso.id, persona.id, metodo)

        if aforo.iAforoActual <= 0 and sTipoMovimiento == 'salida':
            return self._error_con_incidencia('No se puede registrar la salida. La caseta está vacía.', punto_acceso.id, persona.id, metodo)
        
        aforo = self.env['upoferia.control_accesos.control_aforo'].create({
            'iAforoActual': aforo.iAforoActual + 1 if sTipoMovimiento == 'entrada' else aforo.iAforoActual - 1,
            'iAforoMaximo': aforo.iAforoMaximo
            })
        
        self.create({
            'punto_acceso_id': punto_acceso.id,
            'persona_id': persona.id,
            'evento_puerta_id': aforo.evento_puerta_id.id,
            'dtFechaHora': fields.Datetime.now(),
            'sMetodoAcceso': metodo,
            'sTipoMovimiento': sTipoMovimiento
        })
        
        return {
            'ok': True,
            'sNombre': persona.sNombre,
            'sTipoMovimiento': sTipoMovimiento,
            'iAforoActual': aforo.iAforoActual,
            'iAforoMaximo': aforo.iAforoMaximo,
            'message': f'Acceso registrado correctamente para {persona.sNombre}. Aforo actual: {aforo.iAforoActual}/{aforo.iAforoMaximo}.'
        } 

        
    def action_print_registro_acceso(self):
            resgistros = self or self.search([]) # con este cambio si en el list no esta ninguno seleccionado se seleccionan todos en vez de petar
            report = self.env.ref('upoferia.action_upoferia_registro_acceso_report',raise_if_not_found=False)
            if not report:
                report = self.env['ir.actions.report'].search(
                    [('report_name','=','upoferia.upoferia_registro_acceso_template')], limit=1
                )
            
            if not report:
                from odoo.exceptions import UserError
                raise UserError(
                    "No se encontró la accion del informe 'upoferia.action_upoferia_registro_acceso_report' "
                    "ni un reporte con report_name='upoferia.upoferia_registro_acceso_template'."
                )
            
            return report.report_action(resgistros)