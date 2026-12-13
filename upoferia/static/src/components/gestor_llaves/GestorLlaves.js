/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, useState, onWillStart, useRef } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { ConfirmationDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { mensajeError, abrirFormulario } from "@upoferia/components/casetas_comun/utils";

const LLAVE_VACIA = { sCodigoLlave: "", sDescripcion: "", sTipo: "original", numero: false };

class GestorLlaves extends Component {
    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.notification = useService("notification");
        this.dialog = useService("dialog");
        this.modelo = "upoferia.llave";
        this.inputBusqueda = useRef("busqueda");

        this.state = useState({
            llaves: [],
            taquillas: [],
            filtroTipo: "todas",
            formulario: { ...LLAVE_VACIA },
            editandoId: false,
            mostrarFormulario: false,
            guardando: false,
        });

        onWillStart(async () => {
            this.state.taquillas = await this.orm.searchRead("upoferia.rrhh.taquilla", [], ["display_name"]);
            await this.cargar();
        });
    }

    get iMaestras() {
        return this.state.llaves.filter((oLlave) => oLlave.sTipo === "maestra").length;
    }

    async cargar() {
        const lDominio = [];
        const sTexto = this.inputBusqueda.el ? this.inputBusqueda.el.value.trim() : "";
        if (sTexto) {
            lDominio.push("|", ["sCodigoLlave", "ilike", sTexto], ["sDescripcion", "ilike", sTexto]);
        }
        if (this.state.filtroTipo !== "todas") {
            lDominio.push(["sTipo", "=", this.state.filtroTipo]);
        }
        this.state.llaves = await this.orm.searchRead(
            this.modelo,
            lDominio,
            ["sCodigoLlave", "sDescripcion", "sTipo", "numero"],
            { order: "sTipo asc, sCodigoLlave asc" }
        );
    }

    onCambiarFiltro(ev) {
        this.state.filtroTipo = ev.target.value;
        this.cargar();
    }

    nuevaLlave() {
        this.state.formulario = { ...LLAVE_VACIA };
        this.state.editandoId = false;
        this.state.mostrarFormulario = true;
    }

    editarLlave(oLlave) {
        this.state.formulario = {
            sCodigoLlave: oLlave.sCodigoLlave,
            sDescripcion: oLlave.sDescripcion || "",
            sTipo: oLlave.sTipo,
            numero: oLlave.numero ? oLlave.numero[0] : false,
        };
        this.state.editandoId = oLlave.id;
        this.state.mostrarFormulario = true;
    }

    cancelar() {
        this.state.mostrarFormulario = false;
        this.state.editandoId = false;
    }

    async guardar() {
        const oValores = {
            ...this.state.formulario,
            sCodigoLlave: this.state.formulario.sCodigoLlave.trim(),
            numero: this.state.formulario.numero ? Number(this.state.formulario.numero) : false,
        };
        if (!oValores.sCodigoLlave) {
            this.notification.add("El código de la llave es obligatorio.", { type: "warning" });
            return;
        }
        this.state.guardando = true;
        try {
            if (this.state.editandoId) {
                await this.orm.write(this.modelo, [this.state.editandoId], oValores);
                this.notification.add(`Llave ${oValores.sCodigoLlave} actualizada.`, { type: "success" });
            } else {
                await this.orm.create(this.modelo, [oValores]);
                this.notification.add(`Llave ${oValores.sCodigoLlave} creada.`, { type: "success" });
            }
            this.cancelar();
            await this.cargar();
        } catch (oError) {
            this.notification.add(mensajeError(oError), { type: "danger", title: "No se ha podido guardar" });
        } finally {
            this.state.guardando = false;
        }
    }

    borrarLlave(oLlave) {
        this.dialog.add(ConfirmationDialog, {
            title: "Borrar llave",
            body: `¿Seguro que quieres borrar la llave ${oLlave.sCodigoLlave}?`,
            confirmLabel: "Borrar",
            confirm: async () => {
                try {
                    await this.orm.unlink(this.modelo, [oLlave.id]);
                    this.notification.add(`Llave ${oLlave.sCodigoLlave} borrada.`, { type: "success" });
                    await this.cargar();
                } catch (oError) {
                    this.notification.add(mensajeError(oError), { type: "danger", title: "No se ha podido borrar" });
                }
            },
            cancel: () => {},
        });
    }

    abrir(iId) {
        abrirFormulario(this.action, this.modelo, iId);
    }
}

GestorLlaves.template = "owl.GestorLlaves";
GestorLlaves.props = ["*"];

registry.category("actions").add("owl.action_GestorLlaves_js", GestorLlaves);
