/** @odoo-module **/

import { Component } from "@odoo/owl";

export class TarjetaKpiCasetas extends Component {
    onClickTarjeta() {
        if (this.props.onClick) {
            this.props.onClick();
        }
    }
}

TarjetaKpiCasetas.template = "owl.TarjetaKpiCasetas";
TarjetaKpiCasetas.props = {
    titulo: String,
    valor: [Number, String],
    icono: String,
    color: { type: String, optional: true },
    detalle: { type: String, optional: true },
    onClick: { type: Function, optional: true },
};
TarjetaKpiCasetas.defaultProps = {
    color: "granate",
};
