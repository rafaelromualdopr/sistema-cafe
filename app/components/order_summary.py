"""Resumo do pedido, exibido apos o envio."""
from __future__ import annotations

import streamlit as st

from app.models.order import OrderSummary
from app.utils.formatters import format_brl


def render_order_summary(order: OrderSummary) -> None:
    st.success(f"Pedido {order.order_number} enviado!", icon=":material/check_circle:")

    with st.container(border=True):
        st.subheader(f"Pedido {order.order_number}")
        st.write(f"**{order.customer_name}** - {order.team} - Sala {order.room}")
        st.divider()

        for item in order.items:
            coluna_item, coluna_valor = st.columns([3, 1])
            coluna_item.write(f"{item.quantity}x {item.product_name}")
            coluna_valor.write(format_brl(item.subtotal))

        st.divider()
        coluna_total, coluna_valor_total = st.columns([3, 1])
        coluna_total.write("**Total**")
        coluna_valor_total.write(f"**{format_brl(order.total)}**")

    st.info("Pagamento na entrega. Aguarde ser chamado pelo numero do pedido.")
