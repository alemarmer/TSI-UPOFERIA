/** @odoo-module **/

import { Component } from '@odoo/owl';

// Componente hijo: barra de progreso con su porcentaje. Si pasa del 100 % se pinta en rojo
// (pasarse en un gasto es malo) o en verde si excesoMalo es false (pasarse en un ingreso es bueno).
export class BarraProgreso extends Component {
    get ancho() {
        return Math.max(0, Math.min(this.props.porcentaje, 100));
    }

    get clase() {
        if (this.props.porcentaje > 100.005) {
            return this.props.excesoMalo ? "bg-danger" : "bg-success";
        }
        if (this.props.porcentaje >= 99.995) {
            return "bg-success";
        }
        return this.props.color ? `bg-${this.props.color}` : "bg-primary";
    }
}

BarraProgreso.template = 'owl.BarraProgreso';
BarraProgreso.props = {
    porcentaje: Number,
    color: { type: String, optional: true },
    excesoMalo: { type: Boolean, optional: true },
};
BarraProgreso.defaultProps = {
    excesoMalo: true,
};
