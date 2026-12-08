/** @odoo-module **/

import { Component } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

export class BonificacionRacha extends Component {
    static template = "upoferia.BonificacionRacha";
    static props = { ...standardFieldProps };

    get porcentaje() {
        const multiplicador = this.props.record.data[this.props.name];
        return Math.round((multiplicador - 1) * 100);
    }
}

registry.category("fields").add("upoferia_bonificacion_racha", {
    component: BonificacionRacha,
    supportedTypes: ["float"],
});