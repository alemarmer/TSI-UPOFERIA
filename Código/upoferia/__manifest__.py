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
        'views/views.xml',
        'views/templates.xml',
        'views/montaje/cuadrilla_views.xml',
        'views/montaje/plan_montaje_views.xml',
        'views/montaje/fase_montaje_views.xml',
        'views/montaje/tarea_montaje_views.xml',
        'views/montaje/transporte_views.xml',
        'views/material/categoria_material_views.xml',
        'views/material/material_views.xml',
        'views/material/uso_material_views.xml',
        'views/material/prestamo_views.xml',
        'views/material/prestamo_linea_views.xml',
        # Menús (al final: referencian las acciones). Primero el raíz común (menu.xml)
        'views/menu.xml',
        'views/menu_montaje_material.xml',
        # Corrige datos antiguos al actualizar el módulo - Carlos
        'data/tesoreria/actualizar_datos.xml',
        # Datos de prueba de Montaje y Material - Elias (en orden de dependencias)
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
    'assets': {
        # Componentes OWL (static/src/components/<componente>/)
        'web.assets_backend': [
            'upoferia/static/src/components/*/*.js',
            'upoferia/static/src/components/*/*.xml',
            'upoferia/static/src/components/*/*.scss',
        ],
        # Estilos de los informes PDF de Tesorería y Barra - Carlos
        'web.report_assets_common': [
            'upoferia/static/src/reports/tesoreria/*.scss',
        ],
    },
    # only loaded in demonstration mode
    'demo': [
        #'demo/demo.xml',
    ],
    'application': True,
}
