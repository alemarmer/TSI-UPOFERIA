/** @odoo-module **/

import { Component } from "@odoo/owl";

export class SelectorCaseta extends Component {
    onCambio(ev) {
        const iCasetaId = parseInt(ev.target.value, 10);
        this.props.onChange(iCasetaId || false);
    }
}

SelectorCaseta.template = "owl.SelectorCaseta";
SelectorCaseta.props = {
    casetas: Array,
    casetaId: [Number, Boolean],
    onChange: Function,
};
