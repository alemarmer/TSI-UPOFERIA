# -*- coding: utf-8 -*-
"""Controladores web de Tesorería y Barra (Carlos).

- GET  /upoferia/tesoreria/resumen   (http, usuario)  -> resumen de tesorería en JSON
- GET  /upoferia/barra/carta[/<id>]  (http, público)  -> carta de precios de la barra en HTML
- POST /upoferia/tesoreria/cuota/pago (json, usuario)  -> registra (y confirma) el pago de una cuota
"""
from datetime import datetime, time

import pytz

from odoo import fields, http
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.http import request

# Los 14 alérgenos de declaración obligatoria (igual que ALERGENOS_VALIDOS en models/tesoreria/producto.py)
ALERGENOS = ['gluten', 'crustaceos', 'huevo', 'pescado', 'cacahuete', 'soja', 'lacteos', 'frutos de cascara',
             'apio', 'mostaza', 'sesamo', 'sulfitos', 'altramuces', 'moluscos']


class TesoreriaController(http.Controller):

    # ------------------------------------------------------------------
    # 1. Resumen de tesorería en JSON
    # ------------------------------------------------------------------
    @http.route('/upoferia/tesoreria/resumen', type='http', auth='user', methods=['GET'])
    def resumen(self, **kw):
        """Saldos de cajas y cuentas, cuotas por cobrar, ventas de barra de hoy y el presupuesto en curso.
        Se consulta con el usuario que ha iniciado sesión, así que se respetan sus permisos."""
        env = request.env
        try:
            hoy = fields.Date.context_today(env.user)
            cajas = env['upoferia.caja'].search([('bActiva', '=', True)])
            cuentas = env['upoferia.cuenta_bancaria'].search([('bActiva', '=', True)])
            cuotas = env['upoferia.cuota'].search([('selEstadoPago', '!=', 'pagada')])
            tickets = env['upoferia.ticket'].search([('selEstado', '=', 'cobrado'),
                                                     ('dtFecha', '>=', self._inicio_de_hoy(env.user, hoy))])
            presupuesto = env['upoferia.presupuesto'].search([('dFechaInicio', '<=', hoy),
                                                             ('dFechaFin', '>=', hoy)], limit=1)
        except AccessError:
            return request.make_json_response({'error': 'No tienes permiso para ver la tesorería.'}, status=403)

        datos = {
            'fecha': fields.Date.to_string(hoy),
            'cajas': [{'id': c.id, 'nombre': c.sNombre, 'saldo': c.fSaldo} for c in cajas],
            'cuentas': [{'id': c.id, 'banco': c.sBanco, 'iban': c.sIbanFormateado, 'saldo': c.fSaldo} for c in cuentas],
            'total_efectivo': round(sum(cajas.mapped('fSaldo')), 2),
            'total_bancos': round(sum(cuentas.mapped('fSaldo')), 2),
            'cuotas_por_cobrar': {
                'numero': len(cuotas),
                'vencidas': len(cuotas.filtered(lambda c: c.selEstadoPago == 'vencida')),
                'importe': round(sum(cuotas.mapped('fImportePendiente')), 2),
            },
            'ventas_barra_hoy': {
                'tickets': len(tickets),
                'importe': round(sum(tickets.mapped('fTotal')), 2),
            },
            'presupuesto': presupuesto and {
                'id': presupuesto.id,
                'nombre': presupuesto.sNombre,
                'estado': presupuesto.selEstado,
                'ingresos_previstos': presupuesto.fIngresosPrevistos,
                'ingresos_reales': presupuesto.fIngresosReales,
                'gastos_previstos': presupuesto.fGastosPrevistos,
                'gastos_reales': presupuesto.fGastosReales,
                'ejecucion_gasto': presupuesto.fPorcentajeEjecucion,
                'lineas_excedidas': presupuesto.iNumLineasExcedidas,
            } or None,
        }
        return request.make_json_response(datos)

    @staticmethod
    def _inicio_de_hoy(usuario, hoy):
        """Medianoche de hoy en la zona horaria del usuario, pasada a UTC (así se guardan los Datetime)."""
        zona = pytz.timezone(usuario.tz or 'UTC')
        return zona.localize(datetime.combine(hoy, time.min)).astimezone(pytz.utc).replace(tzinfo=None)

    # ------------------------------------------------------------------
    # 2. Carta pública de la barra (HTML)
    # ------------------------------------------------------------------
    @http.route(['/upoferia/barra/carta', '/upoferia/barra/carta/<int:tarifa_id>'],
                type='http', auth='public', methods=['GET'])
    def carta(self, tarifa_id=None, sin=None, **kw):
        """Carta con los productos a la venta, agrupados por tipo y con el precio de la tarifa elegida.
        La tarifa va en la ruta (/carta/3) o como parámetro (?tarifa_id=3); ?sin=gluten oculta los productos
        que llevan ese alérgeno.
        Es pública: se lee con sudo(), pero solo se muestran datos de la carta (nada de ventas ni importes internos)."""
        Tarifa = request.env['upoferia.tarifa'].sudo()
        tarifas = Tarifa.search([('bActiva', '=', True)], order='sNombre')
        if tarifa_id:
            # Desde la ruta llega como int; desde el formulario (?tarifa_id=) llega como texto
            if not str(tarifa_id).isdigit():
                raise request.not_found()
            tarifa = Tarifa.browse(int(tarifa_id)).exists()
            if not tarifa or not tarifa.bActiva:
                raise request.not_found()
        else:
            tarifa = tarifas[:1]

        sin = (sin or '').strip().lower()
        if sin and sin not in ALERGENOS:
            sin = ''

        productos = request.env['upoferia.producto'].sudo().search([('bActivo', '=', True)], order='sNombre')
        secciones = {}
        for producto in productos:
            alergenos = [a.strip().lower() for a in (producto.sAlergenos or '').split(',') if a.strip()]
            if sin and sin in alergenos:
                continue
            seccion = secciones.setdefault(producto.tipo_producto_id.id, {
                'nombre': producto.tipo_producto_id.sRuta or producto.tipo_producto_id.sNombre,
                'productos': [],
            })
            seccion['productos'].append({
                'nombre': producto.sNombre,
                'precio': tarifa.precio_de(producto) if tarifa else producto.fPrecioSocio,
                'alergenos': alergenos,
                'xp': producto.iXpOtorgada,
            })

        return request.render('upoferia.upoferia_carta_template', {
            'secciones': sorted(secciones.values(), key=lambda s: s['nombre']),
            'tarifas': tarifas,
            'tarifa': tarifa,
            'alergenos': ALERGENOS,
            'sin': sin,
            # Símbolo para el euro; para otras monedas, su código ISO (USD, GBP...)
            'moneda': {'EUR': '€'}.get(tarifa.sMoneda or 'EUR', tarifa.sMoneda) if tarifa else '€',
        })

    # ------------------------------------------------------------------
    # 3. Registrar el pago de una cuota (JSON-RPC)
    # ------------------------------------------------------------------
    @http.route('/upoferia/tesoreria/cuota/pago', type='json', auth='user', methods=['POST'])
    def registrar_pago(self, cuota_id, importe=None, metodo_pago_id=None, caja_id=None, confirmar=True, **kw):
        """Crea el movimiento de cobro de una cuota (por lo pendiente o por el importe indicado) y lo confirma.
        Pasa por las mismas validaciones del modelo; si alguna falla no se guarda nada y se devuelve el motivo.

        Parámetros: cuota_id (obligatorio), importe, metodo_pago_id, caja_id (si no se indican: lo pendiente,
        el primer método de pago activo y la primera caja activa) y confirmar (por defecto True)."""
        env = request.env
        try:
            # Si algo falla dentro, se deshace todo lo que se haya hecho en el bloque
            with env.cr.savepoint():
                cuota = env['upoferia.cuota'].browse(int(cuota_id)).exists()
                if not cuota:
                    raise UserError('La cuota %s no existe.' % cuota_id)
                if cuota.fImportePendiente <= 0.005:
                    raise UserError('La cuota %s ya está pagada.' % cuota.sReferencia)

                importe = round(float(importe), 2) if importe not in (None, '') else cuota.fImportePendiente
                if importe <= 0:
                    raise UserError('El importe debe ser mayor que 0.')
                if importe > cuota.fImportePendiente + 0.005:
                    raise UserError('Solo quedan %.2f € pendientes en la cuota %s.'
                                    % (cuota.fImportePendiente, cuota.sReferencia))

                metodo = (env['upoferia.metodo_pago'].browse(int(metodo_pago_id)) if metodo_pago_id
                          else env['upoferia.metodo_pago'].search([('bActivo', '=', True)], limit=1))
                caja = (env['upoferia.caja'].browse(int(caja_id)) if caja_id
                        else env['upoferia.caja'].search([('bActiva', '=', True)], limit=1))
                if not metodo.exists():
                    raise UserError('No hay ningún método de pago activo.')

                movimiento = env['upoferia.movimiento'].create({
                    'selTipo': 'cuota_socio',
                    'fImporte': importe,
                    'cuota_id': cuota.id,
                    'socio_id': cuota.socio_id.id,
                    'metodo_pago_id': metodo.id,
                    'caja_id': caja.exists().id or False,
                    'sConcepto': 'Pago de la cuota %s' % cuota.sReferencia,
                })
                if confirmar:
                    movimiento.btn_confirmar()
                # Fuerza las comprobaciones (@api.constrains) y el recálculo antes de salir del savepoint
                env.flush_all()
        except (ValidationError, UserError, AccessError) as error:
            return {'ok': False, 'error': error.args[0]}

        return {
            'ok': True,
            'movimiento': {'id': movimiento.id, 'referencia': movimiento.sReferencia,
                           'importe': movimiento.fImporte, 'estado': movimiento.selEstado},
            'cuota': {'id': cuota.id, 'referencia': cuota.sReferencia, 'estado_pago': cuota.selEstadoPago,
                      'pagado': cuota.fImportePagado, 'pendiente': cuota.fImportePendiente},
        }
