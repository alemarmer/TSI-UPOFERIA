/** @odoo-module **/

import { registry } from '@web/core/registry';
import { Component, useState, onWillStart } from '@odoo/owl';
import { useService } from "@web/core/utils/hooks";
import { TarjetaKpi } from "@upoferia/components/tesoreria_comun/TarjetaKpi";
import { BarraProgreso } from "@upoferia/components/tesoreria_comun/BarraProgreso";
import { TablaLineas } from "./TablaLineas";
import { euros, fecha, mensajeError, imprimir } from "@upoferia/components/tesoreria_comun/utils";

const LINEA_VACIA = { sConcepto: "", selTipo: "gasto", categoria_economica_id: "", fImportePrevisto: "" };

/**
 * Ejecución del presupuesto: previsto frente a realizado de cada línea, cambio de estado
 * (aprobar, volver a borrador, cerrar) y edición de las líneas mientras está en borrador.
 */
class EjecucionPresupuesto extends Component {
    setup() {
        this.state = useState({
            presupuestos: [],
            presupuestoId: false,
            presupuesto: null,
            lineas: [],
            categorias: [],
            nuevaLinea: { ...LINEA_VACIA },
        });
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.model = "upoferia.presupuesto";
        this.modelLinea = "upoferia.linea_presupuesto";
        this.euros = euros;
        this.fecha = fecha;

        onWillStart(async () => {
            this.state.categorias = await this.orm.searchRead("upoferia.categoria_economica", [], ["sNombre", "selTipo"],
                { order: "sNombre" });
            await this.cargarPresupuestos();
        });
    }

    async cargarPresupuestos(seleccionar = false) {
        this.state.presupuestos = await this.orm.searchRead(this.model, [], ["sNombre", "iEjercicio"], { order: "iEjercicio desc" });
        const id = seleccionar || this.state.presupuestoId || (this.state.presupuestos[0] && this.state.presupuestos[0].id);
        await this.cargarPresupuesto(id);
    }

    async cargarPresupuesto(id) {
        this.state.presupuestoId = id;
        if (!id) {
            this.state.presupuesto = null;
            this.state.lineas = [];
            return;
        }
        const [[presupuesto], lineas] = await Promise.all([
            this.orm.read(this.model, [id], ["sNombre", "iEjercicio", "dFechaInicio", "dFechaFin", "selEstado",
                "fIngresosPrevistos", "fIngresosReales", "fGastosPrevistos", "fGastosReales",
                "fSaldoPrevisto", "fSaldoReal", "fPorcentajeEjecucion", "iNumLineasExcedidas"]),
            this.orm.searchRead(this.modelLinea, [["presupuesto_id", "=", id]],
                ["sConcepto", "selTipo", "categoria_economica_id", "fImportePrevisto", "fImporteRealizado",
                    "fDesviacion", "fPorcentajeEjecucion", "bExcedida"],
                { order: "fImportePrevisto desc" }),
        ]);
        this.state.presupuesto = presupuesto;
        this.state.lineas = lineas;
    }

    // ---- Datos calculados ----
    get ingresos() {
        return this.state.lineas.filter((linea) => linea.selTipo === "ingreso");
    }

    get gastos() {
        return this.state.lineas.filter((linea) => linea.selTipo === "gasto");
    }

    get esBorrador() {
        return this.state.presupuesto && this.state.presupuesto.selEstado === "borrador";
    }

    get esAprobado() {
        return this.state.presupuesto && this.state.presupuesto.selEstado === "aprobado";
    }

    get porcentajeIngresos() {
        const p = this.state.presupuesto;
        return p.fIngresosPrevistos ? (p.fIngresosReales / p.fIngresosPrevistos) * 100 : 0;
    }

    /** Solo se ofrecen las categorías del mismo tipo que la línea (_check_categoria). */
    get categoriasNuevaLinea() {
        return this.state.categorias.filter((categoria) => categoria.selTipo === this.state.nuevaLinea.selTipo);
    }

    // ---- Eventos ----
    cambiarPresupuesto(ev) {
        this.cargarPresupuesto(parseInt(ev.target.value));
    }

    /** Ejecuta un método del modelo y recarga; si el servidor lo rechaza muestra el motivo. Devuelve si ha ido bien. */
    async ejecutar(promesa, exito) {
        try {
            await promesa;
            if (exito) {
                this.notification.add(exito, { type: "success" });
            }
            await this.cargarPresupuesto(this.state.presupuestoId);
            return true;
        } catch (error) {
            this.notification.add(mensajeError(error), { type: "danger", title: "Operación no permitida" });
            return false;
        }
    }

    cambiarEstado(metodo, exito) {
        return this.ejecutar(this.orm.call(this.model, metodo, [[this.state.presupuestoId]]), exito);
    }

    async crearSiguiente() {
        try {
            const accion = await this.orm.call(this.model, "btn_crear_siguiente", [[this.state.presupuestoId]]);
            this.notification.add(`Creado el presupuesto ${this.state.presupuesto.iEjercicio + 1}.`, { type: "success" });
            await this.cargarPresupuestos(accion.res_id);
        } catch (error) {
            this.notification.add(mensajeError(error), { type: "danger", title: "No se ha creado" });
        }
    }

    imprimirInforme() {
        imprimir("upoferia_presupuesto_template", this.state.presupuestoId);
    }

    // ---- Funciones que se pasan como props a TablaLineas ----
    async guardarPrevisto(linea, valor) {
        if (isNaN(valor)) {
            this.notification.add("Escribe un importe.", { type: "warning" });
            return false;
        }
        return await this.ejecutar(this.orm.write(this.modelLinea, [linea.id], { fImportePrevisto: valor }),
            `«${linea.sConcepto}» actualizada.`);
    }

    imputar(linea) {
        return this.ejecutar(this.orm.call(this.modelLinea, "btn_imputar_movimientos", [[linea.id]]),
            `Movimientos imputados a «${linea.sConcepto}».`);
    }

    borrar(linea) {
        if (!window.confirm(`¿Borrar la línea «${linea.sConcepto}»?`)) {
            return;
        }
        return this.ejecutar(this.orm.unlink(this.modelLinea, [linea.id]), `Línea «${linea.sConcepto}» borrada.`);
    }

    // ---- Nueva línea ----
    cambiarTipoNuevaLinea() {
        // Al cambiar de ingreso a gasto (o al revés) la categoría elegida deja de valer
        this.state.nuevaLinea.categoria_economica_id = "";
    }

    async anadirLinea() {
        const linea = this.state.nuevaLinea;
        if (!linea.sConcepto.trim() || !linea.categoria_economica_id || linea.fImportePrevisto === "") {
            this.notification.add("Rellena concepto, categoría e importe.", { type: "warning" });
            return;
        }
        const ok = await this.ejecutar(this.orm.create(this.modelLinea, [{
            presupuesto_id: this.state.presupuestoId,
            sConcepto: linea.sConcepto.trim(),
            selTipo: linea.selTipo,
            categoria_economica_id: parseInt(linea.categoria_economica_id),
            fImportePrevisto: parseFloat(linea.fImportePrevisto),
        }]), `Línea «${linea.sConcepto.trim()}» añadida.`);
        if (ok) {
            this.state.nuevaLinea = { ...LINEA_VACIA, selTipo: linea.selTipo };
        }
    }
}

EjecucionPresupuesto.template = 'owl.EjecucionPresupuesto';
EjecucionPresupuesto.components = { TarjetaKpi, BarraProgreso, TablaLineas };
registry.category('actions').add('owl.action_EjecucionPresupuesto_js', EjecucionPresupuesto);
