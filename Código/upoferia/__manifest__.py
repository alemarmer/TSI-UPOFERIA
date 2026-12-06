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
    'license': 'LGPL-3',

    # any module necessary for this one to work correctly
    'depends': ['base', 'web'],

    # always loaded
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        # Informes de Montaje y Material
        'reports/reports.xml',
        'reports/prestamo_report.xml',
        'reports/plan_montaje_report.xml',
        'reports/material_report.xml',
        'views/views.xml',
        'views/templates.xml',
        # Montaje
        'views/cuadrilla_views.xml',
        'views/plan_montaje_views.xml',
        'views/fase_montaje_views.xml',
        'views/tarea_montaje_views.xml',
        'views/transporte_views.xml',
        # Material y préstamos
        'views/categoria_material_views.xml',
        'views/material_views.xml',
        'views/uso_material_views.xml',
        'views/prestamo_views.xml',
        'views/prestamo_linea_views.xml',
        # Menús (al final: referencian las acciones)
        'views/menu_montaje_material.xml',
        # Datos de prueba de Montaje y Material (en orden de dependencias)
        'demo/upoferia.cuadrilla.csv',
        'demo/upoferia.plan_montaje.csv',
        'demo/upoferia.fase_montaje.csv',
        'demo/upoferia.tarea_montaje.csv',
        'demo/upoferia.transporte.csv',
        'demo/upoferia.categoria_material.csv',
        'demo/upoferia.material.csv',
        'demo/upoferia.uso_material.csv',
        'demo/upoferia.prestamo.csv',
        'demo/upoferia.prestamo_linea.csv',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'upoferia/static/src/components/*/*.js',
            'upoferia/static/src/components/*/*.xml',
            'upoferia/static/src/components/*/*.scss',
        ],
    },
    'application': True,
}

