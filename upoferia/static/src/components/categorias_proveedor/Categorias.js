/** @odoo-module **/

import { registry } from '@web/core/registry';
import { Component, useState, onWillStart, useRef } from '@odoo/owl';
import { useService } from "@web/core/utils/hooks";

class CategoriasComponent extends Component {
    setup() {
        this.state = useState({
            categoria: {sNombre: "", iColor: 0},
            categoriaList: [],
            isEdit: false,
            activeId: false,
        })
        this.orm = useService("orm")
        this.model = "upoferia.categoria_proveedor"
        this.searchInput = useRef("search-input")

        onWillStart(async ()=>{
            await this.getAllCategorias()
        })
    }

    async getAllCategorias(){
        this.state.categoriaList = await this.orm.searchRead(this.model, [], ["sNombre", "iColor"])
    }

    addCategoria(){
        this.resetForm()
        this.state.activeId = false
        this.state.isEdit = false
    }

    editCategoria(categoria){
        this.state.activeId = categoria.id
        this.state.isEdit = true
        this.state.categoria = {sNombre: categoria.sNombre, iColor: categoria.iColor}
    }

    async saveCategoria(){
        if (!this.state.isEdit){
            await this.orm.create(this.model, [this.state.categoria])
        } else {
            await this.orm.write(this.model, [this.state.activeId], this.state.categoria)
        }

        const closeBtn = document.querySelector('#categoriaModal [data-bs-dismiss="modal"]');
        if (closeBtn) closeBtn.click();

        this.resetForm()
        await this.getAllCategorias()
    }

    resetForm(){
        this.state.categoria = {sNombre: "", iColor: 0}
    }

    async deleteCategoria(categoria){
        await this.orm.unlink(this.model, [categoria.id])
        await this.getAllCategorias()
    }

    async searchCategorias(){
        const text = this.searchInput.el.value
        this.state.categoriaList = await this.orm.searchRead(this.model, [['sNombre', 'ilike', text]], ["sNombre", "iColor"])
    }

    async updateColor(e, categoria){
        await this.orm.write(this.model, [categoria.id], {iColor: e.target.value})
        await this.getAllCategorias()
    }
}

CategoriasComponent.template = 'owl.CategoriasComponent';
registry.category('actions').add('owl.action_CategoriasComponent_js', CategoriasComponent);
