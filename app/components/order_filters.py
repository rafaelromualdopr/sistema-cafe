"""Filtros de pedidos, usados na fila e nos pagamentos."""
from __future__ import annotations

import streamlit as st

from app.models.order import Order


def render_order_filters(orders: list[Order], key_prefix: str) -> list[Order]:
    """Desenha busca e filtro por equipe, e devolve os pedidos que passaram."""
    equipes = sorted({order.team for order in orders})

    coluna_busca, coluna_equipe = st.columns([1, 2])
    busca = coluna_busca.text_input(
        "Buscar",
        placeholder="Nome ou numero",
        key=f"{key_prefix}_busca",
        label_visibility="collapsed",
    )
    selecionadas = coluna_equipe.multiselect(
        "Equipes",
        equipes,
        placeholder="Todas as equipes",
        key=f"{key_prefix}_equipes",
        label_visibility="collapsed",
    )

    resultado = orders
    if selecionadas:
        resultado = [order for order in resultado if order.team in selecionadas]

    termo = busca.strip().lower()
    if termo:
        resultado = [
            order
            for order in resultado
            if termo in order.customer_name.lower() or termo == str(order.order_number)
        ]
    return resultado
