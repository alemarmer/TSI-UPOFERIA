/** @odoo-module **/

import { Component } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

export class NivelSocio extends Component {
    static template = "upoferia.NivelSocio";
    static props = { ...standardFieldProps };

    get nivel() {
        return this.props.record.data[this.props.name];
    }
}

registry.category("fields").add("upoferia_nivel_socio", {
    component: NivelSocio,
    supportedTypes: ["integer"],
});