/** @odoo-module **/

import { registry } from '@web/core/registry';
import { Component, useState, onWillStart, onMounted, onWillUnmount } from '@odoo/owl';
import { useService } from "@web/core/utils/hooks";
import { TarjetaKpi } from "@upoferia/components/tesoreria_comun/TarjetaKpi";
import { euros, fecha, mensajeError, abrirFormulario } from "@upoferia/components/tesoreria_comun/utils";

// Cada cuánto se recargan los datos solos (ms)
const REFRESCO = 60000;

/**
 * Panel de tesorería: saldo de cajas y cuentas, cuotas por cobrar, ventas de barra del día
 * y los últimos movimientos, que se pueden confirmar o anular desde aquí.
 */
class PanelTesoreria extends Component {
    setup() {
        this.state = useState({
            cajas: [],
            cuentas: [],
            cuotas: [],
            tickets: [],
            movimientos: [],
            filtroEstado: "borrador",
            cargando: true,
            actualizado: "",
        });
        this.orm = useService("orm");
        this.action = useService("action");
        this.notification = useService("notification");
        this.model = "upoferia.movimiento";
        this.euros = euros;
        this.fecha = fecha;

        onWillStart(async () => {
            await this.cargar();
        });
        // Al mostrarse empieza a refrescarse solo; al salir se para (si no, seguiría pidiendo datos)
        onMounted(() => {
            this.intervalo = setInterval(() => this.cargar(), REFRESCO);
        });
        onWillUnmount(() => {
            clearInterval(this.intervalo);
        });
    }

    async cargar() {
        this.state.cargando = true;
        try {
            const [cajas, cuentas, cuotas, tickets] = await Promise.all([
                this.orm.searchRead("upoferia.caja", [["bActiva", "=", true]], ["sNombre", "sUbicacion", "fSaldo"]),
                this.orm.searchRead("upoferia.cuenta_bancaria", [["bActiva", "=", true]], ["sBanco", "sIbanFormateado", "fSaldo"]),
                this.orm.searchRead("upoferia.cuota", [["selEstadoPago", "!=", "pagada"]], ["selEstadoPago", "fImportePendiente"]),
                this.orm.searchRead("upoferia.ticket", [["dtFecha", ">=", this.inicioDeHoy()], ["selEstado", "=", "cobrado"]], ["fTotal"]),
            ]);
            Object.assign(this.state, { cajas, cuentas, cuotas, tickets });
            await this.cargarMovimientos();
            this.state.actualizado = new Date().toLocaleTimeString("es-ES");
        } catch (error) {
            this.notification.add(mensajeError(error), { type: "danger", title: "No se pudo cargar el panel" });
        } finally {
            this.state.cargando = false;
        }
    }

    async cargarMovimientos() {
        const dominio = this.state.filtroEstado === "todos" ? [] : [["selEstado", "=", this.state.filtroEstado]];
        this.state.movimientos = await this.orm.searchRead(this.model, dominio,
            ["sReferencia", "dFecha", "selTipo", "selNaturaleza", "fImporte", "selEstado", "sConcepto", "caja_id", "cuenta_bancaria_id"],
            { order: "dFecha desc, id desc", limit: 15 });
    }

    /** Medianoche de hoy en UTC con el formato que espera el servidor ("AAAA-MM-DD HH:MM:SS"). */
    inicioDeHoy() {
        const hoy = new Date();
        hoy.setHours(0, 0, 0, 0);
        return hoy.toISOString().slice(0, 19).replace("T", " ");
    }

    // ---- Datos calculados para la plantilla ----
    get saldoCajas() {
        return this.state.cajas.reduce((total, caja) => total + caja.fSaldo, 0);
    }

    get saldoBancos() {
        return this.state.cuentas.reduce((total, cuenta) => total + cuenta.fSaldo, 0);
    }

    get pendienteCuotas() {
        return this.state.cuotas.reduce((total, cuota) => total + cuota.fImportePendiente, 0);
    }

    get numCuotasVencidas() {
        return this.state.cuotas.filter((cuota) => cuota.selEstadoPago === "vencida").length;
    }

    get ventasHoy() {
        return this.state.tickets.reduce((total, ticket) => total + ticket.fTotal, 0);
    }

    // ---- Acciones ----
    async cambiarFiltro(estado) {
        this.state.filtroEstado = estado;
        await this.cargarMovimientos();
    }

    async ejecutar(movimiento, metodo, texto) {
        try {
            await this.orm.call(this.model, metodo, [[movimiento.id]]);
            this.notification.add(`Movimiento ${movimiento.sReferencia} ${texto}.`, { type: "success" });
            await this.cargar();
        } catch (error) {
            // Las validaciones del modelo (fecha futura, caja desactivada...) llegan aquí
            this.notification.add(mensajeError(error), { type: "danger", title: movimiento.sReferencia });
        }
    }

    confirmar(movimiento) {
        return this.ejecutar(movimiento, "btn_confirmar", "confirmado");
    }

    anular(movimiento) {
        return this.ejecutar(movimiento, "btn_anular", "anulado");
    }

    abrir(movimiento) {
        abrirFormulario(this.action, this.model, movimiento.id);
    }

    nuevoMovimiento() {
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: this.model,
            views: [[false, "form"]],
            target: "current",
        });
    }
}

PanelTesoreria.template = 'owl.PanelTesoreria';
PanelTesoreria.components = { TarjetaKpi };
registry.category('actions').add('owl.action_PanelTesoreria_js', PanelTesoreria);
