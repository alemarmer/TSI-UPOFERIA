# -*- coding: utf-8 -*-

import re, hashlib, base64, io
from PIL import Image, ImageOps
from odoo import models, fields, api


class Persona(models.Model):
    _name = 'upoferia.socios.persona'
    _description = 'Persona'
    _rec_name = 'sDni'
    _rec_names_search = 'sNombre'
    
    sDni = fields.Char(string="DNI", size=9, required=True)
    sNombre = fields.Char("Nombre")
    sTelefono = fields.Char("Teléfono", size=9, required=True)
    sCodigoPersona = fields.Char("Código Persona", compute='_compute_codigo_persona', store=True, readonly=True)
    sQrNombre = fields.Char("Nombre QR", readonly=True)
    binImagenQR = fields.Binary("Código QR", attachment=True, readonly=True, store=False, compute='_compute_qr_imagen')
    sEmail = fields.Char("Correo", required=True)
    sDireccionCalle = fields.Char("Calle")
    sDireccionCiudad = fields.Char("Ciudad")
    sDireccionCodigoPostal = fields.Char("Código Postal")
    
    invitaciones_recibidas_ids = fields.One2many('upoferia.socios.invitacion_acceso', 'persona_id', string="Invitaciones recibidas")
    consentimiento_biometrico_ids = fields.One2many('upoferia.socios.consentimiento_biometrico', 'persona_id', string="Consentimientos biométricos")
    registro_accesos_ids = fields.One2many('upoferia.control_accesos.registro_accesos', 'persona_id', string='Registros de accesos')
    
    bTieneRostro = fields.Boolean("Cara registrada", compute="_compute_tiene_rostro", store=False, readonly=True)

    @api.depends('consentimiento_biometrico_ids.bEstado', 'consentimiento_biometrico_ids.sDatosBiometricos', 'consentimiento_biometrico_ids.dFechaRenovacion')    
    def _compute_tiene_rostro(self):
        for persona in self:
            persona.bTieneRostro = False
            for consentimiento in persona.consentimiento_biometrico_ids:
                if (consentimiento.bEstado and consentimiento.sDatosBiometricos and consentimiento.dFechaRenovacion and consentimiento.dFechaRenovacion >= fields.Date.today()):                    
                    persona.bTieneRostro = True
                    break
            
    @api.depends('sDni')
    def _compute_codigo_persona(self):
        for persona in self:
            if persona.sDni:
                persona.sCodigoPersona = hashlib.md5(persona.sDni.encode()).hexdigest()[:12]
            else:
                persona.sCodigoPersona = False

    @api.depends('sCodigoPersona')
    def _compute_qr_imagen(self):
        for persona in self:
            if not persona.sCodigoPersona:
                persona.binImagenQR = False
                persona.sQrNombre = False
                continue

            png = self.env['ir.actions.report'].barcode('QR', persona.sCodigoPersona, width=300, height=300)

            # Si no ponemos fondo y borde da fallo al escanear
            qr = Image.open(io.BytesIO(png)).convert('RGBA')
            lienzo = Image.new('RGB', qr.size, 'white')
            lienzo.paste(qr, mask=qr.split()[3])
            lienzo = ImageOps.expand(lienzo, border=40, fill='white')
            buffer = io.BytesIO()
            lienzo.save(buffer, format='PNG')
            persona.binImagenQR = base64.b64encode(buffer.getvalue())
            persona.sQrNombre = f"qr_{persona.sCodigoPersona}.png"

    @api.constrains('sDni')
    def _check_dni(self):
        LETRAS_DNI = "TRWAGMYFPDXBNJZSQVHLCKE"
        for record in self:
            if not re.match(r"^\d{8}[A-Z]$", record.sDni):
                raise models.ValidationError('El DNI debe tener 8 números y una letra.')
            elif LETRAS_DNI[int(record.sDni[:8]) % 23] != record.sDni[8]:
                raise models.ValidationError("La letra del DNI no es válida.")
            
    @api.constrains('sTelefono')
    def _check_telefono(self):
        for record in self:
            if len(record.sTelefono) != 9:
                raise models.ValidationError('El teléfono debe tener 9 dígitos.')
            elif not record.sTelefono.isdigit():
                raise models.ValidationError('El teléfono solo debe contener números.')
            
    @api.constrains('sEmail')
    def _check_email(self):
        for record in self:
            if record.sEmail and not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", record.sEmail):
                raise models.ValidationError('El correo no es válido.')
            
    _sql_constraints = [('dni_unique', 'UNIQUE("sDni")', 'Ya existe un registro con este DNI.'),('codigo_persona_unique', 'UNIQUE("sCodigoPersona")', 'Ya existe un registro con este Código Persona.')]
    
    def action_registrar_cara(self):
        self.ensure_one()
        consentimiento = self.consentimiento_biometrico_ids[:1]
        return {
            'type': 'ir.actions.act_window',
            'name': 'Registrar cara',
            'res_model': 'upoferia.socios.consentimiento_biometrico',
            'view_mode': 'form',
            'res_id': consentimiento.id if consentimiento else False,
            'target': 'new',
            'context': {'default_persona_id': self.id},
        }