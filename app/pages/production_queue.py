"""Producao > Fila: o que a cozinha usa durante o evento."""
from __future__ import annotations

import streamlit as st

from app.components.layout import page_header, render_flash, set_flash, show_error
from app.components.order_card import OrderAction, render_order_card
from app.components.order_filters import render_order_filters
from app.core.exceptions import AppError
from app.models.enums import OrderStatus
from app.models.order import Order
from app.services.event_service import EventService
from app.services.order_service import OrderService

service = OrderService()

page_header("Fila de pedidos")
render_flash()

try:
    evento = EventService().get_open()
except AppError as exc:
    show_error(exc)
    st.stop()

if evento is None:
    st.info("Nenhum evento aberto. Abra um evento em Administracao > Evento.")
    st.stop()

try:
    pedidos = service.list_queue(evento.id)
except AppError as exc:
    show_error(exc)
    st.stop()


def aplicar_acao(order: Order, action: OrderAction) -> None:
    acoes = {
        OrderAction.ADVANCE: service.advance,
        OrderAction.REVERT: service.revert,
        OrderAction.CANCEL: service.cancel,
    }
    try:
        atualizado = acoes[action](order)
    except AppError as exc:
        show_error(exc)
    else:
        set_flash(f"Pedido {atualizado.order_number}: {atualizado.order_status.label.lower()}.")
        st.rerun()


if not pedidos:
    st.success("Nenhum pedido na fila.", icon=":material/check_circle:")
    st.stop()

visiveis = render_order_filters(pedidos, key_prefix="fila")

em_espera = [order for order in visiveis if order.order_status is OrderStatus.EM_ESPERA]
em_producao = [order for order in visiveis if order.order_status is OrderStatus.EM_PRODUCAO]

coluna_espera, coluna_producao = st.columns(2)

with coluna_espera:
    st.subheader(f"Em espera ({len(em_espera)})")
    for pedido in em_espera:
        acao = render_order_card(pedido)
        if acao:
            aplicar_acao(pedido, acao)

with coluna_producao:
    st.subheader(f"Em producao ({len(em_producao)})")
    for pedido in em_producao:
        acao = render_order_card(pedido)
        if acao:
            aplicar_acao(pedido, acao)

if not visiveis:
    st.info("Nenhum pedido corresponde ao filtro.")
