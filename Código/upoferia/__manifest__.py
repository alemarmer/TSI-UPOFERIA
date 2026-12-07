# -*- coding: utf-8 -*-
{
    'name': "upoferia",

    'summary': "Gestión del modulo de UPOFERIA",

    'description': """
Long description of module's purpose
    """,

    'author': "TSI - UPOFERIA",
    'website': "https://www.upo.es",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'web'],

    # always loaded
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        
        'reports/reports.xml',
        'reports/socio_report.xml',
        'reports/registro_accesos_report.xml',
        'reports/consentimiento_biometrico_report.xml',
        'reports/tipo_socio_report.xml',
        'reports/registro_xp_report.xml',
        'reports/temporada_pase_report.xml',
        'reports/clan_report.xml',
        'reports/cuadrante_turnos_report.xml',     
        'reports/turnos_periodo_report.xml',       
        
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
        'views/menu.xml',
        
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
        'demo/upoferia.gamificacion.clan.csv',
        'demo/upoferia.gamificacion.temporada_pase.csv',
        'demo/upoferia.gamificacion.recompensa.csv',
        'demo/upoferia.gamificacion.registro_xp.csv',
        'demo/upoferia.gamificacion.mision.csv',
        'demo/upoferia.gamificacion.mision_descubrimiento.csv',
        'demo/upoferia.gamificacion.mision_evento.csv',
        'demo/upoferia.gamificacion.mision_social.csv',
        'demo/upoferia.gamificacion.racha.csv',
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
        
    ],
    # only loaded in demonstration mode
    'demo': [

    ],
    
    'application': True,    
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
        ],
    },
        
}

