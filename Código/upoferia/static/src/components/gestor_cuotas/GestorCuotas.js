/** @odoo-module **/

import { registry } from '@web/core/registry';
import { Component, useState, onWillStart, useRef } from '@odoo/owl';
import { useService } from "@web/core/utils/hooks";
import { rpc } from "@web/core/network/rpc";
import { BarraProgreso } from "@upoferia/components/tesoreria_comun/BarraProgreso";
import { euros, fecha, mensajeError, abrirFormulario, imprimir } from "@upoferia/components/tesoreria_comun/utils";

const ESTADOS = [
    { clave: "por_cobrar", nombre: "Por cobrar", color: "primary" },
    { clave: "vencida", nombre: "Vencidas", color: "danger" },
    { clave: "parcial", nombre: "Pago parcial", color: "warning" },
    { clave: "pendiente", nombre: "Pendientes", color: "info" },
    { clave: "pagada", nombre: "Pagadas", color: "success" },
    { clave: "todas", nombre: "Todas", color: "secondary" },
];

/**
 * Gestor de cuotas de socios: lista por estado de pago con lo pagado y lo pendiente,
 * y desde cada cuota se registra el pago, se renueva o se imprime su estado.
 */
class GestorCuotas extends Component {
    setup() {
        this.state = useState({
            cuotas: [],
            filtro: "por_cobrar",
            ejercicio: false,
            ejercicios: [],
            ocupadoId: false,
        });
        this.orm = useService("orm");
        this.action = useService("action");
        this.notification = useService("notification");
        this.model = "upoferia.cuota";
        this.campos = ["sReferencia", "socio_id", "tipo_cuota_id", "bonificacion_id", "iEjercicio", "dFechaVencimiento",
            "fImporteFinal", "fImportePagado", "fImportePendiente", "selEstadoPago"];
        this.searchInput = useRef("search-input");
        this.estados = ESTADOS;
        this.euros = euros;
        this.fecha = fecha;

        onWillStart(async () => {
            await this.getAllCuotas();
        });
    }

    async getAllCuotas() {
        const texto = this.searchInput.el ? this.searchInput.el.value.trim() : "";
        const dominio = texto ? ["|", ["sReferencia", "ilike", texto], ["socio_id", "ilike", texto]] : [];
        this.state.cuotas = await this.orm.searchRead(this.model, dominio, this.campos,
            { order: "dFechaVencimiento asc, sReferencia" });
        this.state.ejercicios = [...new Set(this.state.cuotas.map((cuota) => cuota.iEjercicio))].sort().reverse();
    }

    // ---- Datos calculados ----
    cumpleFiltro(cuota, filtro) {
        if (filtro === "todas") {
            return true;
        }
        if (filtro === "por_cobrar") {
            return cuota.selEstadoPago !== "pagada";
        }
        return cuota.selEstadoPago === filtro;
    }

    get cuotasDelEjercicio() {
        return this.state.cuotas.filter((cuota) => !this.state.ejercicio || cuota.iEjercicio === this.state.ejercicio);
    }

    get cuotasVisibles() {
        return this.cuotasDelEjercicio.filter((cuota) => this.cumpleFiltro(cuota, this.state.filtro));
    }

    contar(filtro) {
        return this.cuotasDelEjercicio.filter((cuota) => this.cumpleFiltro(cuota, filtro)).length;
    }

    get totales() {
        const cuotas = this.cuotasVisibles;
        return {
            importe: cuotas.reduce((suma, cuota) => suma + cuota.fImporteFinal, 0),
            pagado: cuotas.reduce((suma, cuota) => suma + cuota.fImportePagado, 0),
            pendiente: cuotas.reduce((suma, cuota) => suma + cuota.fImportePendiente, 0),
        };
    }

    porcentajePagado(cuota) {
        return cuota.fImporteFinal ? (cuota.fImportePagado / cuota.fImporteFinal) * 100 : 100;
    }

    colorEstado(estado) {
        return { pagada: "success", vencida: "danger", parcial: "warning", pendiente: "info" }[estado] || "secondary";
    }

    // ---- Eventos ----
    cambiarFiltro(filtro) {
        this.state.filtro = filtro;
    }

    cambiarEjercicio(ev) {
        this.state.ejercicio = ev.target.value ? parseInt(ev.target.value) : false;
    }

    async buscar(ev) {
        if (ev.key === "Enter") {
            await this.getAllCuotas();
        }
    }

    async limpiarBusqueda() {
        this.searchInput.el.value = "";
        await this.getAllCuotas();
    }

    // ---- Acciones sobre una cuota (llaman a los botones del modelo) ----
    async registrarPago(cuota) {
        this.state.ocupadoId = cuota.id;
        try {
            // Crea el movimiento de cobro por lo pendiente; se abre para elegir el método y confirmarlo
            const accion = await this.orm.call(this.model, "btn_registrar_pago", [[cuota.id]]);
            this.notification.add(`Movimiento de ${euros(cuota.fImportePendiente)} creado para ${cuota.sReferencia}.`,
                { type: "success" });
            await abrirFormulario(this.action, "upoferia.movimiento", accion.res_id);
        } catch (error) {
            this.notification.add(mensajeError(error), { type: "danger", title: cuota.sReferencia });
        } finally {
            this.state.ocupadoId = false;
        }
    }

    /** Cobra en efectivo lo pendiente y lo confirma, llamando al controlador /upoferia/tesoreria/cuota/pago. */
    async cobroRapido(cuota) {
        if (!window.confirm(`¿Cobrar ${euros(cuota.fImportePendiente)} en efectivo de la cuota ${cuota.sReferencia}?`)) {
            return;
        }
        this.state.ocupadoId = cuota.id;
        try {
            const resultado = await rpc("/upoferia/tesoreria/cuota/pago", { cuota_id: cuota.id, confirmar: true });
            if (resultado.ok) {
                this.notification.add(`${resultado.movimiento.referencia} confirmado: la cuota ${cuota.sReferencia} ` +
                    `queda ${resultado.cuota.estado_pago}.`, { type: "success" });
                await this.getAllCuotas();
            } else {
                // El controlador devuelve el motivo cuando una validación del modelo lo impide
                this.notification.add(resultado.error, { type: "danger", title: cuota.sReferencia });
            }
        } catch (error) {
            this.notification.add(mensajeError(error), { type: "danger", title: cuota.sReferencia });
        } finally {
            this.state.ocupadoId = false;
        }
    }

    async renovar(cuota) {
        this.state.ocupadoId = cuota.id;
        try {
            await this.orm.call(this.model, "btn_renovar", [[cuota.id]]);
            this.notification.add(`Emitida la cuota ${cuota.iEjercicio + 1} de ${cuota.socio_id[1]}.`, { type: "success" });
            await this.getAllCuotas();
        } catch (error) {
            this.notification.add(mensajeError(error), { type: "danger", title: cuota.sReferencia });
        } finally {
            this.state.ocupadoId = false;
        }
    }

    abrir(cuota) {
        abrirFormulario(this.action, this.model, cuota.id);
    }

    imprimirCuota(cuota) {
        imprimir("upoferia_cuota_template", cuota.id);
    }
}

GestorCuotas.template = 'owl.GestorCuotas';
GestorCuotas.components = { BarraProgreso };
registry.category('actions').add('owl.action_GestorCuotas_js', GestorCuotas);
