from odoo import models, fields, api
import re


class CuentaBancaria(models.Model):
    _name = 'upoferia.cuenta_bancaria'
    _description = 'Cuenta bancaria de la caseta'
    _rec_name = 'sIban'
    _order = 'sBanco'

    sIban = fields.Char(string="IBAN", required=True, size=34, help="Identificador único de la cuenta bancaria")
    sBanco = fields.Char(string="Banco", required=True)
    sTitular = fields.Char(string="Titular", required=True)
    bActiva = fields.Boolean(string="Activa", default=True)
    # Campos calculados
    sIbanFormateado = fields.Char(string="IBAN (formato)", compute='_compute_iban_formateado', store=True)
    fSaldo = fields.Float(string="Saldo", digits=(10, 2), compute='_compute_saldo', store=True,
                          help="Ingresos menos gastos confirmados que han pasado por esta cuenta")
    iNumMovimientos = fields.Integer(string="Nº de movimientos", compute='_compute_saldo', store=True)
    # Relaciones
    movimiento_ids = fields.One2many('upoferia.movimiento', 'cuenta_bancaria_id', string="Movimientos")

    _sql_constraints = [
        ('iban_unique', 'UNIQUE("sIban")', 'Ya existe una cuenta bancaria con ese IBAN.'),
    ]

    @staticmethod
    def _normalizar_iban(iban):
        return (iban or '').replace(' ', '').upper()

    @staticmethod
    def _iban_valido(iban):
        """Comprueba el formato y el dígito de control (módulo 97) de un IBAN."""
        if not re.fullmatch(r'[A-Z]{2}\d{2}[A-Z0-9]{11,30}', iban):
            return False
        if iban.startswith('ES') and len(iban) != 24:
            return False
        reordenado = iban[4:] + iban[:4]
        numerico = ''.join(str(int(c, 36)) for c in reordenado)
        return int(numerico) % 97 == 1

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    @api.constrains('sIban')
    def _check_iban(self):
        for record in self:
            if not self._iban_valido(self._normalizar_iban(record.sIban)):
                raise models.ValidationError('El IBAN «%s» no es válido. Revisa que esté completo y bien escrito.' % record.sIban)

    @api.constrains('sBanco')
    def _check_banco(self):
        for record in self:
            if len(record.sBanco.strip()) < 2:
                raise models.ValidationError('El nombre del banco no puede estar vacío.')

    @api.constrains('sTitular')
    def _check_titular(self):
        for record in self:
            if not record.sTitular.strip():
                raise models.ValidationError('El titular de la cuenta no puede estar vacío.')

    @api.constrains('sTitular')
    def _check_titular_con_letras(self):
        for record in self:
            if not any(c.isalpha() for c in record.sTitular):
                raise models.ValidationError('El titular debe ser un nombre de persona o entidad, no solo números.')

    @api.constrains('bActiva')
    def _check_desactivar_con_saldo(self):
        for record in self:
            if not record.bActiva and abs(record.fSaldo) > 0.005:
                raise models.ValidationError('La cuenta %s todavía tiene %.2f € de saldo: no se puede desactivar.'
                                      % (record.sIbanFormateado, record.fSaldo))

    # ------------------------------------------------------------------
    # Reglas de negocio
    # ------------------------------------------------------------------
    @api.depends('sIban')
    def _compute_iban_formateado(self):
        for record in self:
            iban = self._normalizar_iban(record.sIban)
            record.sIbanFormateado = ' '.join(iban[i:i + 4] for i in range(0, len(iban), 4))

    @api.depends('movimiento_ids.selEstado', 'movimiento_ids.fImporteFirmado')
    def _compute_saldo(self):
        for record in self:
            confirmados = record.movimiento_ids.filtered(lambda m: m.selEstado == 'confirmado')
            record.fSaldo = sum(confirmados.mapped('fImporteFirmado'))
            record.iNumMovimientos = len(record.movimiento_ids)

    @api.model_create_multi
    def create(self, vals_list):
        # El IBAN se guarda siempre sin espacios y en mayúsculas para que la unicidad funcione
        for vals in vals_list:
            if vals.get('sIban'):
                vals['sIban'] = self._normalizar_iban(vals['sIban'])
        return super().create(vals_list)

    def write(self, vals):
        if vals.get('sIban'):
            vals['sIban'] = self._normalizar_iban(vals['sIban'])
            if self.filtered('movimiento_ids'):
                raise models.ValidationError('No se puede cambiar el IBAN de una cuenta que ya tiene movimientos.')
        return super().write(vals)

    def unlink(self):
        if self.mapped('movimiento_ids'):
            raise models.ValidationError('No se pueden borrar cuentas bancarias con movimientos; desactívalas.')
        return super().unlink()

    def btn_activar(self):
        for record in self:
            record.update({'bActiva': True})

    def btn_desactivar(self):
        for record in self:
            record.update({'bActiva': False})

    @api.onchange('sIban')
    def onchange_iban(self):
        if self.sIban:
            self.update({'sIban': self._normalizar_iban(self.sIban)})
            if not self._iban_valido(self.sIban):
                return {
                    'warning': {
                        'title': 'IBAN incorrecto',
                        'message': 'El IBAN no tiene un formato válido o su dígito de control no cuadra.'
                    }
                }

    @api.onchange('bActiva')
    def onchange_activa(self):
        if not self.bActiva:
            return {
                'warning': {
                    'title': 'Cuenta desactivada',
                    'message': 'La cuenta no podrá usarse en nuevos movimientos, pero se conservan los que ya tiene.'
                }
            }
