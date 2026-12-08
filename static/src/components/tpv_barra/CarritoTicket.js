/** @odoo-module **/

import { Component } from '@odoo/owl';
import { euros } from "@upoferia/components/tesoreria_comun/utils";

/**
 * Componente hijo del TPV: el ticket que se está montando.
 * No guarda estado propio: recibe las líneas por props y avisa al padre (TpvBarra)
 * con las funciones que este le pasa (onCambiarCantidad, onQuitar, onVaciar, onGuardar).
 */
export class CarritoTicket extends Component {
    setup() {
        this.euros = euros;
    }

    get total() {
        return this.props.lineas.reduce((suma, linea) => suma + linea.precio * linea.cantidad, 0);
    }

    get unidades() {
        return this.props.lineas.reduce((suma, linea) => suma + linea.cantidad, 0);
    }

    get xp() {
        return this.props.lineas.reduce((suma, linea) => suma + linea.producto.iXpOtorgada * linea.cantidad, 0);
    }
}

CarritoTicket.template = 'owl.CarritoTicket';
CarritoTicket.props = {
    lineas: Array,
    tarifaNombre: { type: String, optional: true },
    guardando: Boolean,
    onCambiarCantidad: Function,
    onQuitar: Function,
    onVaciar: Function,
    onGuardar: Function,
};
