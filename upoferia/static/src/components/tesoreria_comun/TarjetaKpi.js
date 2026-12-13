/** @odoo-module **/

import { Component } from '@odoo/owl';

// Componente hijo: tarjeta con un indicador. El padre le pasa los datos por props.
export class TarjetaKpi extends Component {}

TarjetaKpi.template = 'owl.TarjetaKpi';
TarjetaKpi.props = {
    titulo: String,
    valor: String,
    detalle: { type: String, optional: true },
    icono: { type: String, optional: true },
    // verde, rojo, dorado, azul
    color: { type: String, optional: true },
};
TarjetaKpi.defaultProps = {
    icono: "fa-eur",
    color: "azul",
};
