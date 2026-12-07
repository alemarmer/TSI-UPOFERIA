/** @odoo-module **/

import { registry } from '@web/core/registry';
import { Component, useState, onWillStart, onMounted, useRef } from '@odoo/owl';
import { useService } from "@web/core/utils/hooks";
import { CarritoTicket } from "./CarritoTicket";
import { euros, mensajeError, abrirFormulario, imprimir, precioConTarifa } from "@upoferia/components/tesoreria_comun/utils";

// Igual que CANTIDAD_MAXIMA en models/tesoreria/linea_ticket.py
const CANTIDAD_MAXIMA = 99;

/**
 * TPV de la barra: se eligen productos, se monta el ticket y se guarda o se cobra.
 * Al cobrar se llama a btn_cobrar del ticket, que crea el movimiento de tesorería.
 */
class TpvBarra extends Component {
    setup() {
        this.state = useState({
            productos: [],
            tarifas: [],
            tarifaId: false,
            tipoId: false,
            busqueda: "",
            lineas: [],
            guardando: false,
            ultimoTicket: null,
        });
        this.orm = useService("orm");
        this.action = useService("action");
        this.notification = useService("notification");
        this.model = "upoferia.ticket";
        this.searchInput = useRef("search-input");
        this.euros = euros;

        onWillStart(async () => {
            await this.cargarCatalogo();
        });
        // El cursor se queda en el buscador para poder teclear nada más entrar
        onMounted(() => {
            this.searchInput.el.focus();
        });
    }

    async cargarCatalogo() {
        const [productos, tarifas] = await Promise.all([
            this.orm.searchRead("upoferia.producto", [["bActivo", "=", true]],
                ["sNombre", "sCodigoInterno", "fPrecioSocio", "iXpOtorgada", "sAlergenos", "tipo_producto_id"],
                { order: "sNombre" }),
            this.orm.searchRead("upoferia.tarifa", [["bActiva", "=", true]], ["sNombre", "fPorcentajeAjuste"], { order: "sNombre" }),
        ]);
        this.state.productos = productos;
        this.state.tarifas = tarifas;
        if (!tarifas.some((tarifa) => tarifa.id === this.state.tarifaId)) {
            this.state.tarifaId = tarifas.length ? tarifas[0].id : false;
        }
    }

    // ---- Datos calculados ----
    get tarifa() {
        return this.state.tarifas.find((tarifa) => tarifa.id === this.state.tarifaId) || null;
    }

    /** Tipos de producto que tienen algo a la venta (sacados de los propios productos). */
    get tipos() {
        const tipos = new Map();
        for (const producto of this.state.productos) {
            tipos.set(producto.tipo_producto_id[0], producto.tipo_producto_id[1]);
        }
        return [...tipos].map(([id, nombre]) => ({ id, nombre }));
    }

    get productosVisibles() {
        const texto = this.state.busqueda.trim().toLowerCase();
        return this.state.productos.filter((producto) =>
            (!this.state.tipoId || producto.tipo_producto_id[0] === this.state.tipoId) &&
            (!texto || producto.sNombre.toLowerCase().includes(texto) || producto.sCodigoInterno.toLowerCase().includes(texto)));
    }

    precio(producto) {
        return precioConTarifa(producto, this.tarifa);
    }

    // ---- Filtros ----
    buscar() {
        this.state.busqueda = this.searchInput.el.value;
    }

    elegirTipo(tipoId) {
        this.state.tipoId = tipoId;
    }

    /** Al cambiar de tarifa se recalcula el precio de lo que ya está en el ticket. */
    cambiarTarifa(ev) {
        this.state.tarifaId = parseInt(ev.target.value);
        for (const linea of this.state.lineas) {
            linea.precio = this.precio(linea.producto);
        }
    }

    // ---- Ticket (las funciones que se pasan como props a CarritoTicket) ----
    anadir(producto) {
        // Un producto solo puede ir en una línea del ticket (_check_producto_repetido): se suma cantidad
        const linea = this.state.lineas.find((l) => l.producto.id === producto.id);
        if (linea) {
            this.cambiarCantidad(linea, 1);
        } else {
            this.state.lineas.push({ producto, cantidad: 1, precio: this.precio(producto) });
        }
    }

    cambiarCantidad(linea, cambio) {
        const cantidad = linea.cantidad + cambio;
        if (cantidad > CANTIDAD_MAXIMA) {
            this.notification.add(`Como mucho ${CANTIDAD_MAXIMA} unidades por línea.`, { type: "warning" });
        } else if (cantidad < 1) {
            this.quitar(linea);
        } else {
            linea.cantidad = cantidad;
        }
    }

    quitar(linea) {
        this.state.lineas = this.state.lineas.filter((l) => l.producto.id !== linea.producto.id);
    }

    vaciar() {
        this.state.lineas = [];
    }

    async guardar(cobrar) {
        if (!this.state.tarifaId) {
            this.notification.add("No hay ninguna tarifa activa.", { type: "danger" });
            return;
        }
        this.state.guardando = true;
        let ticketId = false;
        try {
            // El precio de cada línea lo pone el servidor con la tarifa del ticket (linea_ticket.create)
            [ticketId] = await this.orm.create(this.model, [{
                tarifa_id: this.state.tarifaId,
                linea_ids: this.state.lineas.map((linea) => [0, 0, {
                    producto_id: linea.producto.id,
                    iCantidad: linea.cantidad,
                }]),
            }]);
            const [ticket] = await this.orm.read(this.model, [ticketId], ["sReferencia", "fTotal"]);
            this.state.ultimoTicket = ticket;
            this.vaciar();
            if (cobrar) {
                // Cierra el ticket y crea el movimiento de cobro en borrador; se abre para confirmarlo
                const accion = await this.orm.call(this.model, "btn_cobrar", [[ticketId]]);
                this.notification.add(`Ticket ${ticket.sReferencia} cobrado (${euros(ticket.fTotal)}). Confirma el movimiento.`,
                    { type: "success" });
                await abrirFormulario(this.action, "upoferia.movimiento", accion.res_id);
            } else {
                this.notification.add(`Ticket ${ticket.sReferencia} guardado abierto.`, { type: "info" });
            }
        } catch (error) {
            const titulo = ticketId ? "El ticket se ha guardado, pero no se ha podido cobrar" : "No se ha podido guardar el ticket";
            this.notification.add(mensajeError(error), { type: "danger", title: titulo });
        } finally {
            this.state.guardando = false;
        }
    }

    imprimirUltimo() {
        imprimir("upoferia_ticket_template", this.state.ultimoTicket.id);
    }

    abrirUltimo() {
        abrirFormulario(this.action, this.model, this.state.ultimoTicket.id);
    }
}

TpvBarra.template = 'owl.TpvBarra';
TpvBarra.components = { CarritoTicket };
registry.category('actions').add('owl.action_TpvBarra_js', TpvBarra);
