/** @odoo-module **/

import { registry } from '@web/core/registry';
import { Component, useState } from '@odoo/owl';

class ContadorComponente extends Component {
    setup() {
        this.state = useState({ value: 0 });
    }

    sumar() {
        this.state.value++;
    }

    restar() {
        if (this.state.value > 0) {
            this.state.value--;
        }
    }
}

ContadorComponente.template = 'owl.ContadorComponente';
registry.category('actions').add('owl.action_ContadorComponente_js', ContadorComponente);