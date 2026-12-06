# -*- coding: utf-8 -*-
{
    'name': "upoferia",

    'summary': "Gestión del modulo de UPOFERIA",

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
    'depends': ['base',
                'web',],

    # always loaded
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/caseta_view.xml',
        'views/zona_caseta_view.xml',
        'views/mesa_view.xml',
        'views/mobiliario_caseta_view.xml',
        'views/elemento_seguridad_view.xml',
        'views/licencia_view.xml',
        'views/llave_view.xml',
        'views/copia_llave_view.xml',
        'views/inspector_view.xml',
        'views/inspeccion_view.xml',
        'views/inspeccion_inspector_view.xml',
        'views/punto_control_view.xml',
        'views/incidencia_view.xml',
        'views/mantenimiento_view.xml',
        'views/menuCasetasEIncidencias.xml',
        'views/acciones_owl_casetas.xml',
        'report/informe_inspeccion.xml',
    ],

    'assets': {
        'web.assets_backend': [
            'upoferia/static/src/components/**/*',
        ],
        'web.report_assets_common': [
            'upoferia/static/src/reports/**/*',
        ],
    },
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
        'demo/casetaEInstalaciones/upoferia.caseta.csv',
        'demo/casetaEInstalaciones/upoferia.zona_caseta.csv',
        'demo/casetaEInstalaciones/upoferia.mesa.csv',
        'demo/casetaEInstalaciones/upoferia.mobiliario_caseta.csv',
        'demo/casetaEInstalaciones/upoferia.elemento_seguridad.csv',
        'demo/casetaEInstalaciones/upoferia.licencia.csv',
        'demo/casetaEInstalaciones/upoferia.llave.csv',
        'demo/inspeccionesEIncidencias/upoferia.inspector.csv',
        'demo/inspeccionesEIncidencias/upoferia.inspeccion.csv',
        'demo/inspeccionesEIncidencias/upoferia.inspeccion_inspector.csv',
        'demo/inspeccionesEIncidencias/upoferia.punto_control.csv',
        'demo/inspeccionesEIncidencias/upoferia.incidencia.csv',
        'demo/inspeccionesEIncidencias/upoferia.mantenimiento.csv',
    ],
}

