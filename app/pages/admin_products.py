"""Administracao > Produtos: cadastro, edicao e ativacao do cardapio."""
from __future__ import annotations

import streamlit as st

from app.components.layout import page_header, render_flash, set_flash, show_error
from app.components.product_form import render_product_form
from app.core.exceptions import AppError
from app.models.product import Product
from app.services.product_service import ProductService
from app.utils.formatters import format_brl

service = ProductService()

page_header("Produtos", "O que aparece no cardapio dos participantes.")
render_flash()


def _render_product_row(product: Product) -> None:
    situacao = "Ativo" if product.is_active else "Inativo"
    titulo = f"{product.name} - {format_brl(product.price)} ({situacao})"

    with st.expander(titulo):
        dados = render_product_form(f"editar_{product.id}", product=product)
        if dados:
            try:
                service.update(product.id, dados.name, dados.category, dados.price)
            except AppError as exc:
                show_error(exc)
            else:
                set_flash(f"Produto '{dados.name}' atualizado.")
                st.rerun()

        rotulo = "Desativar" if product.is_active else "Reativar"
        if st.button(rotulo, key=f"situacao_{product.id}", use_container_width=True):
            try:
                service.set_active(product.id, not product.is_active)
            except AppError as exc:
                show_error(exc)
            else:
                set_flash(f"Produto '{product.name}' {rotulo.lower()[:-1]}do.")
                st.rerun()

        if product.is_active:
            st.caption("Produtos nao sao excluidos: os pedidos ja feitos dependem deles.")


aba_lista, aba_novo = st.tabs(["Cardapio", "Novo produto"])

with aba_novo:
    dados_novo = render_product_form("novo_produto", submit_label="Cadastrar")
    if dados_novo:
        try:
            service.create(dados_novo.name, dados_novo.category, dados_novo.price)
        except AppError as exc:
            show_error(exc)
        else:
            set_flash(f"Produto '{dados_novo.name}' cadastrado.")
            st.rerun()

with aba_lista:
    try:
        produtos = service.list_all()
    except AppError as exc:
        show_error(exc)
        produtos = []

    if not produtos:
        st.info("Nenhum produto cadastrado. Use a aba 'Novo produto'.")
    else:
        categoria_atual = ""
        for produto in produtos:
            if produto.category != categoria_atual:
                categoria_atual = produto.category
                st.subheader(categoria_atual)
            _render_product_row(produto)
