# -*- coding: utf-8 -*-
{
    'name': "upoferia",

    'summary': "Gestión del modulo de UPOFERIA",

    'description': """Gestion de tesoreria (movimientos, cuotas, presupuestos, cajas, cuentas bancarias, metodos de pago, tickets y productos de barra) y de montaje y material (cuadrillas, planes de montaje, transportes, material y prestamos).""",

    'author': "TSI - UPOFERIA",
    'website': "https://www.upo.es",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/18.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',
    'license': 'LGPL-3',

    # any module necessary for this one to work correctly
    'depends': ['base', 'web'],

    # always loaded
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        
        # Informes (primero las acciones y después las plantillas)
        'reports/socios/socios_reports.xml',
        'reports/socios/socio_report.xml',
        'reports/socios/consentimiento_biometrico_report.xml',
        'reports/socios/tipo_socio_report.xml',
        'reports/control_accesos/control_accesos_reports.xml',
        'reports/control_accesos/registro_accesos_report.xml',
        'reports/gamificacion/gamificacion_reports.xml',
        'reports/gamificacion/registro_xp_report.xml',
        'reports/gamificacion/temporada_pase_report.xml',
        'reports/gamificacion/clan_report.xml',
        'reports/rrhh/cuadrante_turnos_report.xml',
        'reports/rrhh/turnos_periodo_report.xml',
        
        'views/socios/persona_view.xml',
        'views/socios/socio_view.xml',
        'views/socios/beneficiario_view.xml',
        'views/socios/tipo_socio_view.xml',
        'views/socios/consentimiento_biometrico_view.xml',
        'views/socios/invitacion_acceso_view.xml',
        'views/control_accesos/punto_acceso_view.xml',
        'views/control_accesos/control_aforo_view.xml',
        'views/control_accesos/incidencia_puerta_view.xml',
        'views/control_accesos/registro_accesos_view.xml',
        'views/turnos/fichaje_view.xml',
        'views/control_accesos/identificacion_acceso_view.xml',
        'views/gamificacion/mision_view.xml',
        'views/gamificacion/mision_descubrimiento_view.xml',
        'views/gamificacion/mision_evento_view.xml',
        'views/gamificacion/mision_social_view.xml',
        'views/gamificacion/racha_view.xml',
        'views/gamificacion/recompensa_view.xml',
        'views/gamificacion/registro_xp_view.xml',
        'views/gamificacion/temporada_pase_view.xml',
        'views/gamificacion/clan_view.xml',
        # Personal (RRHH y Turnos) - Juanjo
        'views/rrhh/empleado_view.xml',
        'views/rrhh/disponibilidad_view.xml',
        'views/rrhh/certificacion_view.xml',
        'views/rrhh/ausencia_view.xml',
        'views/rrhh/contrato_laboral_view.xml',
        'views/rrhh/despido_view.xml',
        'views/rrhh/entrega_uniforme_view.xml',
        'views/rrhh/taquilla_view.xml',
        'views/rrhh/asignacion_taquilla_view.xml',
        'views/rrhh/curso_formacion_view.xml',
        'views/rrhh/formacion_empleado_view.xml',
        'views/rrhh/cuadrante_wizard_view.xml',   # antes que turno_view.xml (lo usa el botón de Turno)
        'views/rrhh/turno_view.xml',
        'views/rrhh/cuadrante_web.xml',    # página del cuadrante semanal (la sirve el controlador)
        'views/rrhh/panel_view.xml',      # después de menu.xml: usa menu_personal como padre
        # Informes de Tesorería y Barra - Carlos (primero las acciones y después las plantillas)
        'reports/tesoreria/tesoreria_reports.xml',
        'reports/tesoreria/presupuesto_report.xml',
        'reports/tesoreria/cuota_report.xml',
        'reports/tesoreria/ticket_report.xml',
        # Informes de Montaje y Material - Elias (primero las acciones y después las plantillas)
        'reports/montaje/montaje_reports.xml',
        'reports/montaje/plan_montaje_report.xml',
        'reports/material/material_reports.xml',
        'reports/material/prestamo_report.xml',
        'reports/material/material_report.xml',
        # Tesorería - Carlos
        'views/tesoreria/movimiento_view.xml',
        'views/tesoreria/cuota_view.xml',
        'views/tesoreria/presupuesto_view.xml',
        'views/tesoreria/linea_presupuesto_view.xml',
        'views/tesoreria/tipo_cuota_view.xml',
        'views/tesoreria/bonificacion_view.xml',
        'views/tesoreria/metodo_pago_view.xml',
        'views/tesoreria/caja_view.xml',
        'views/tesoreria/cuenta_bancaria_view.xml',
        'views/tesoreria/categoria_economica_view.xml',
        'views/tesoreria/ticket_view.xml',
        'views/tesoreria/linea_ticket_view.xml',
        'views/tesoreria/producto_view.xml',
        'views/tesoreria/tipo_producto_view.xml',
        'views/tesoreria/tarifa_view.xml',
        'views/tesoreria/carta_template.xml',
        # Montaje y Material - Elias
        'views/templates.xml',
        'views/montaje/cuadrilla_view.xml',
        'views/montaje/plan_montaje_view.xml',
        'views/montaje/fase_montaje_view.xml',
        'views/montaje/tarea_montaje_view.xml',
        'views/montaje/transporte_view.xml',
        'views/material/categoria_material_view.xml',
        'views/material/material_view.xml',
        'views/material/uso_material_view.xml',
        'views/material/prestamo_view.xml',
        'views/material/prestamo_linea_view.xml',
        # Menús (al final: referencian las acciones). Primero el raíz común (menu.xml)
        'views/menu.xml',
        'views/menu_montaje_material.xml',
        # Compras, Proveedores, Patrocinios, Casetas, Inspecciones, Eventos, Concursos y Caballos - Pablo, Antonio y Adam
        'reports/compras/compras_reports.xml',
        'reports/compras/transaccion_report.xml',
        'reports/proveedores/proveedores_reports.xml',
        'reports/proveedores/proveedor_report.xml',
        'reports/patrocinios/patrocinios_reports.xml',
        'reports/patrocinios/marca_report.xml',
        'reports/patrocinios/espacio_publicitario_report.xml',
        'views/compras/tipo_transaccion_view.xml',
        'views/compras/transaccion_view.xml',
        'views/compras/linea_transaccion_view.xml',
        'views/proveedores/categoria_proveedor_view.xml',
        'views/proveedores/proveedor_view.xml',
        'views/patrocinios/marca_view.xml',
        'views/patrocinios/patrocinio_view.xml',
        'views/patrocinios/exhibicion_marca_view.xml',
        'views/patrocinios/espacio_publicitario_view.xml',
        'views/patrocinios/servicio_view.xml',
        'views/patrocinios/servicio_proveedor_view.xml',
        'views/patrocinios/tecnico_view.xml',
        'views/menu_compras_patrocinios.xml',
        'views/casetaEInstalaciones/caseta_view.xml',
        'views/casetaEInstalaciones/zona_caseta_view.xml',
        'views/casetaEInstalaciones/mesa_view.xml',
        'views/casetaEInstalaciones/mobiliario_caseta_view.xml',
        'views/casetaEInstalaciones/elemento_seguridad_view.xml',
        'views/casetaEInstalaciones/licencia_view.xml',
        'views/casetaEInstalaciones/llave_view.xml',
        'views/casetaEInstalaciones/copia_llave_view.xml',
        'views/inspeccionesEIncidencias/inspector_view.xml',
        'views/inspeccionesEIncidencias/inspeccion_view.xml',
        'views/inspeccionesEIncidencias/inspeccion_inspector_view.xml',
        'views/inspeccionesEIncidencias/punto_control_view.xml',
        'views/inspeccionesEIncidencias/incidencia_view.xml',
        'views/inspeccionesEIncidencias/mantenimiento_view.xml',
        'views/menuCasetasEIncidencias.xml',
        'views/acciones_owl_casetas.xml',
        'reports/inspeccionesEIncidencias/informe_inspeccion.xml',
        'views/programacionEventos/tipo_evento_views.xml',
        'views/programacionEventos/evento_views.xml',
        'views/programacionEventos/actuacion_views.xml',
        'views/programacionEventos/reserva_views.xml',
        'views/programacionEventos/artista_views.xml',
        'views/concursos/concurso_views.xml',
        'views/caballosCarruajes/caballo_views.xml',
        'views/caballosCarruajes/carruaje_views.xml',
        'views/caballosCarruajes/salida_views.xml',
        'views/owl_views.xml',
        'views/menuEventosCaballos.xml',
        'reports/concursos/concursos_reports.xml',
        'reports/concursos/concurso_report.xml',
        'reports/caballosCarruajes/caballosCarruajes_reports.xml',
        'reports/caballosCarruajes/salida_report.xml',
        # Corrige datos antiguos al actualizar el módulo - Carlos
        'data/tesoreria/actualizar_datos.xml',
        # Datos de prueba de Socios, Control de accesos, Turnos, Gamificación y RRHH
        'demo/socios/upoferia.socios.tipo_socio.csv',
        'demo/socios/upoferia.socios.persona.csv',
        'demo/socios/upoferia.socios.socio.csv',
        'demo/socios/upoferia.socios.beneficiario.csv',
        'demo/socios/upoferia.socios.invitacion_acceso.csv',
        'demo/socios/upoferia.socios.consentimiento_biometrico.csv',
        'demo/control_accesos/upoferia.control_accesos.punto_acceso.csv',
        'demo/control_accesos/upoferia.control_accesos.evento_puerta.csv',
        'demo/control_accesos/upoferia.control_accesos.control_aforo.csv',
        'demo/control_accesos/upoferia.control_accesos.registro_accesos.csv',
        'demo/control_accesos/upoferia.control_accesos.incidencia_puerta.csv',
        'demo/turnos/upoferia.turnos.fichaje.csv',
        'demo/gamificacion/upoferia.gamificacion.clan.csv',
        'demo/gamificacion/upoferia.gamificacion.temporada_pase.csv',
        'demo/gamificacion/upoferia.gamificacion.recompensa.csv',
        'demo/gamificacion/upoferia.gamificacion.registro_xp.csv',
        'demo/gamificacion/upoferia.gamificacion.mision.csv',
        'demo/gamificacion/upoferia.gamificacion.mision_descubrimiento.csv',
        'demo/gamificacion/upoferia.gamificacion.mision_evento.csv',
        'demo/gamificacion/upoferia.gamificacion.mision_social.csv',
        'demo/gamificacion/upoferia.gamificacion.racha.csv',
        'demo/rrhh/upoferia.rrhh.taquilla.csv',
        'demo/rrhh/upoferia.rrhh.curso_formacion.csv',
        'demo/rrhh/upoferia.rrhh.empleado.csv',
        'demo/rrhh/upoferia.rrhh.disponibilidad.csv',
        'demo/rrhh/upoferia.rrhh.certificacion.csv',
        'demo/rrhh/upoferia.rrhh.contrato_laboral.csv',
        'demo/rrhh/upoferia.rrhh.despido.csv',
        'demo/rrhh/upoferia.rrhh.entrega_uniforme.csv',
        'demo/rrhh/upoferia.rrhh.asignacion_taquilla.csv',
        'demo/rrhh/upoferia.rrhh.formacion_empleado.csv',
        'demo/rrhh/upoferia.rrhh.turno.csv',
        'demo/rrhh/upoferia.rrhh.ausencia.csv',
        # Datos de prueba de Montaje y Material - Elias (después de RRHH: las cuadrillas usan sus empleados)
        'demo/montaje/upoferia.montaje.cuadrilla.csv',
        'demo/montaje/upoferia.montaje.cuadrilla_empleado.csv',
        'demo/montaje/upoferia.montaje.plan_montaje.csv',
        'demo/montaje/upoferia.montaje.fase_montaje.csv',
        'demo/montaje/upoferia.montaje.tarea_montaje.csv',
        'demo/montaje/upoferia.montaje.transporte.csv',
        'demo/material/upoferia.material.categoria_material.csv',
        'demo/material/upoferia.material.material.csv',
        'demo/material/upoferia.material.uso_material.csv',
        'demo/material/upoferia.material.prestamo.csv',
        'demo/material/upoferia.material.prestamo_linea.csv',
        # Datos de prueba de Pablo, Antonio y Adam (después de Socios: usan sus personas)
        'demo/casetaEInstalaciones/upoferia.caseta.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/casetaEInstalaciones/upoferia.zona_caseta.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/casetaEInstalaciones/upoferia.mesa.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/casetaEInstalaciones/upoferia.mobiliario_caseta.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/casetaEInstalaciones/upoferia.elemento_seguridad.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/casetaEInstalaciones/upoferia.licencia.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/casetaEInstalaciones/upoferia.llave.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/programacionEventos/upoferia.tipo_evento.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/programacionEventos/upoferia.evento.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/concursos/upoferia.concurso.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/concursos/upoferia.premio.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/concursos/upoferia.jurado.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/concursos/upoferia.participacion_concurso.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/programacionEventos/upoferia.artista.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/programacionEventos/upoferia.artista_disciplina.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/programacionEventos/upoferia.actuacion.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/programacionEventos/upoferia.reserva.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/caballosCarruajes/upoferia.caballo.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/caballosCarruajes/upoferia.carruaje.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/caballosCarruajes/upoferia.salida.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/compras/upoferia.tipo_transaccion.csv', # Los tipos de transaccion (PED, ALB, FAC, ABO, CON) se cargan siempre porque los necesita el modulo.
        'demo/proveedores/upoferia.categoria_proveedor.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/proveedores/upoferia.proveedor.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/patrocinios/upoferia.servicio.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/patrocinios/upoferia.servicio_proveedor.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/patrocinios/upoferia.tecnico.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/patrocinios/upoferia.marca.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/patrocinios/upoferia.espacio_publicitario.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/patrocinios/upoferia.exhibicion_marca.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/patrocinios/upoferia.patrocinio.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/compras/upoferia.transaccion.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/compras/upoferia.linea_transaccion.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/inspeccionesEIncidencias/upoferia.inspector.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/inspeccionesEIncidencias/upoferia.inspeccion.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/inspeccionesEIncidencias/upoferia.inspeccion_inspector.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/inspeccionesEIncidencias/upoferia.punto_control.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/inspeccionesEIncidencias/upoferia.incidencia.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        'demo/inspeccionesEIncidencias/upoferia.mantenimiento.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
    ],
    'assets': {
        'web.assets_backend': [
            'upoferia/static/src/gamificacion/nivel_socio.js',
            'upoferia/static/src/gamificacion/nivel_socio.xml',
            'upoferia/static/src/gamificacion/estado_mision.js',
            'upoferia/static/src/gamificacion/estado_mision.xml',
            'upoferia/static/src/gamificacion/bonificacion_racha.js',
            'upoferia/static/src/gamificacion/bonificacion_racha.xml',
            'upoferia/static/src/gamificacion/detalle_mision.js',
            'upoferia/static/src/gamificacion/detalle_mision.xml',
            'upoferia/static/src/gamificacion/progreso_nivel.js',
            'upoferia/static/src/gamificacion/progreso_nivel.xml',
            'upoferia/static/src/js/main.js',
            'upoferia/static/src/js/components/identificacion_acceso.js',
            'upoferia/static/src/xml/identificacion_acceso.xml',
            'upoferia/static/src/scss/identificacion_acceso.scss',
            'upoferia/static/src/js/fields/descriptor_facial.js',
            'upoferia/static/src/xml/descriptor_facial.xml',
            'upoferia/static/src/rrhh/css/*.css',
            'upoferia/static/src/rrhh/js/*.js',
            'upoferia/static/src/rrhh/xml/*.xml',
            # Componentes OWL (static/src/components/<componente>/)
            'upoferia/static/src/components/*/*.js',
            'upoferia/static/src/components/*/*.xml',
            'upoferia/static/src/components/*/*.scss',
            'upoferia/static/src/components/*/*.css',
        ],
        # Estilos de los informes PDF de Tesorería y Barra - Carlos
        'web.report_assets_common': [
            'upoferia/static/src/reports/tesoreria/*.scss',
            # Estilos del informe de inspección - Antonio
            'upoferia/static/src/reports/inspecciones/*.css',
        ],
    },
    # only loaded in demonstration mode
    'demo': [
    ],
    'application': True,
}
