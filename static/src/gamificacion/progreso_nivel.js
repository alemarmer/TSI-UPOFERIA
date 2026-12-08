/** @odoo-module **/

import { Component } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

export class ProgresoNivel extends Component {
    static template = "upoferia.ProgresoNivel";
    static props = { ...standardFieldProps };

    get porcentaje() {
        return this.props.record.data[this.props.name];
    }
}

registry.category("fields").add("upoferia_progreso_nivel", {
    component: ProgresoNivel,
    supportedTypes: ["integer"],
});