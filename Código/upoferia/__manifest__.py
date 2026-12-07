# -*- coding: utf-8 -*-
{
    'name': "upoferia",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','web'],

    # always loaded
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/templates.xml',
        # Personal (RRHH y Turnos) - Juanjo
        'views/RRHH/empleado_views.xml',
        'views/RRHH/disponibilidad_views.xml',
        'views/RRHH/certificacion_views.xml',
        'views/RRHH/ausencia_views.xml',
        'views/RRHH/contrato_laboral_views.xml',
        'views/RRHH/despido_views.xml',
        'views/RRHH/entrega_uniforme_views.xml',
        'views/RRHH/taquilla_views.xml',
        'views/RRHH/asignacion_taquilla_views.xml',
        'views/RRHH/curso_formacion_views.xml',
        'views/RRHH/formacion_empleado_views.xml',
        'views/RRHH/cuadrante_wizard_views.xml',   # antes que turno_views.xml (lo usa el botón de Turno)
        'views/RRHH/turno_views.xml',
        'report/RRHH/cuadrante_turnos_report.xml',     # IF-19: rejilla empleados × días
        'report/RRHH/turnos_periodo_report.xml',       # IF-19: turnos por día con sus empleados
        'views/RRHH/menus.xml',
        'views/RRHH/panel_views.xml',      # después de menus.xml: usa menu_personal como padre
        'views/RRHH/cuadrante_web.xml',    # página del cuadrante semanal (la sirve el controlador)
    ],
    # Componentes OWL de Personal (widgets y panel): los comodines recogen todos los ficheros de cada carpeta
    'assets': {
        'web.assets_backend': [
            'upoferia/static/src/rrhh/css/*.css',
            'upoferia/static/src/rrhh/js/*.js',
            'upoferia/static/src/rrhh/xml/*.xml',
        ],
    },
    # only loaded in demonstration mode
    'demo': [
        # Personal (RRHH y Turnos) - Juanjo: un CSV por modelo, en orden de dependencias
        'demo/RRHH/upoferia.rrhh.taquilla.csv',
        'demo/RRHH/upoferia.rrhh.curso_formacion.csv',
        'demo/RRHH/upoferia.rrhh.empleado.csv',
        'demo/RRHH/upoferia.rrhh.disponibilidad.csv',
        'demo/RRHH/upoferia.rrhh.certificacion.csv',
        'demo/RRHH/upoferia.rrhh.contrato_laboral.csv',
        'demo/RRHH/upoferia.rrhh.despido.csv',
        'demo/RRHH/upoferia.rrhh.entrega_uniforme.csv',
        'demo/RRHH/upoferia.rrhh.asignacion_taquilla.csv',
        'demo/RRHH/upoferia.rrhh.formacion_empleado.csv',
        'demo/RRHH/upoferia.rrhh.turno.csv',
        'demo/RRHH/upoferia.rrhh.ausencia.csv',
    ],
}

