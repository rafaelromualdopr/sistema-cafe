"""Formulario de produto, reutilizado no cadastro e na edicao."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

import streamlit as st

from app.models.product import NAME_MAX_LENGTH, Product
from app.utils.constants import DEFAULT_CATEGORY, PRODUCT_CATEGORIES


@dataclass(frozen=True)
class ProductFormData:
    name: str
    category: str
    price: Decimal


def render_product_form(
    form_key: str, product: Product | None = None, submit_label: str = "Salvar"
) -> ProductFormData | None:
    """Retorna os dados quando o formulario e enviado, ou None enquanto nao for."""
    categories = list(PRODUCT_CATEGORIES)
    category_index = (
        categories.index(product.category)
        if product and product.category in categories
        else categories.index(DEFAULT_CATEGORY)
    )

    with st.form(form_key, clear_on_submit=product is None):
        name = st.text_input(
            "Nome", value=product.name if product else "", max_chars=NAME_MAX_LENGTH
        )
        coluna_categoria, coluna_preco = st.columns(2)
        category = coluna_categoria.selectbox("Categoria", categories, index=category_index)
        price = coluna_preco.number_input(
            "Preco (R$)",
            min_value=0.0,
            step=0.50,
            format="%.2f",
            value=float(product.price) if product else 0.0,
        )
        enviado = st.form_submit_button(submit_label, type="primary", use_container_width=True)

    if not enviado:
        return None
    return ProductFormData(name=name, category=category, price=Decimal(str(price)))
