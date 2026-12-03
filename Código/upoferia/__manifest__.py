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
    'depends': ['base', 'web'],

    # always loaded
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/tipo_evento_views.xml',
        'views/evento_views.xml',
        'views/actuacion_views.xml',
        'views/concurso_views.xml',
        'views/reserva_views.xml',
        'views/artista_views.xml',
        'views/caballo_views.xml',
        'views/carruaje_views.xml',
        'views/salida_views.xml',
        'views/owl_views.xml',
        'views/menu.xml',
        'reports/reports.xml',
        'reports/concurso_report.xml',
        'reports/salida_report.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/upoferia.persona.csv',
        'demo/upoferia.socio.csv',
        'demo/upoferia.caseta.csv',
        'demo/upoferia.mesa.csv',
        'demo/upoferia.tipo_evento.csv',
        'demo/upoferia.evento.csv',
        'demo/upoferia.concurso.csv',
        'demo/upoferia.premio.csv',
        'demo/upoferia.jurado.csv',
        'demo/upoferia.participacion_concurso.csv',
        'demo/upoferia.artista.csv',
        'demo/upoferia.artista_disciplina.csv',
        'demo/upoferia.actuacion.csv',
        'demo/upoferia.reserva.csv',
        'demo/upoferia.caballo.csv',
        'demo/upoferia.carruaje.csv',
        'demo/upoferia.salida.csv',
    ],
    'assets': {
        'web.assets_backend': [
            'upoferia/static/src/components/*/*.js',
            'upoferia/static/src/components/*/*.xml',
        ],
    },
    'application': True,
}