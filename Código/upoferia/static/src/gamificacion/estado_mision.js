/** @odoo-module **/

import { Component } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

export class EstadoMision extends Component {
    static template = "upoferia.EstadoMision";
    static props = { ...standardFieldProps };

    get completada() {
        return this.props.record.data[this.props.name];
    }
}

registry.category("fields").add("upoferia_estado_mision", {
    component: EstadoMision,
    supportedTypes: ["boolean"],
});