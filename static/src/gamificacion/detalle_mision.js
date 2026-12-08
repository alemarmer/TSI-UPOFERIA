/** @odoo-module **/

import { Component, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

export class DetalleMision extends Component {
    static template = "upoferia.DetalleMision";
    static props = { ...standardFieldProps };

    setup() {
        this.estado = useState({ abierto: false });
    }

    get descripcion() {
        return this.props.record.data[this.props.name];
    }

    cambiarDetalle() {
        this.estado.abierto = !this.estado.abierto;
    }
}

registry.category("fields").add("upoferia_detalle_mision", {
    component: DetalleMision,
    supportedTypes: ["text"],
});