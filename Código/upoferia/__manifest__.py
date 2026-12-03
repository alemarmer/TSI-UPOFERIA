# -*- coding: utf-8 -*-
{
    'name': "upoferia",

    'summary': """Gestion de la feria: compras, proveedores y patrocinios""",

    'description': """Gestion de transacciones con proveedores, categorias de proveedor, marcas, patrocinios, exhibiciones, espacios publicitarios, servicios y tecnicos.""",

    'author': "TSI - UPO",
    'website': "https://www.upo.es",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/18.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'web'],

    'data': [
            'security/security.xml',
            'security/ir.model.access.csv',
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
            'views/menu.xml',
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
        ],
    # only loaded in demonstration mode
    'demo': [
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
