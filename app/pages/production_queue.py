"""Producao > Fila: o que a cozinha usa durante o evento.

A fila fica dentro de um fragmento que se atualiza sozinho: pedidos chegam de
celulares diferentes e ninguem vai lembrar de apertar "atualizar" com a fila
andando. Recarregar so este trecho evita piscar a tela inteira.
"""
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

REFRESH_SECONDS = 10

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

# Desligavel porque a atualizacao fecha caixas de confirmacao abertas.
atualizar_sozinho = st.toggle(
    f"Atualizar a cada {REFRESH_SECONDS} segundos", value=True, key="fila_auto"
)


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
        # A pagina inteira, e nao so o fragmento, para o aviso aparecer no topo.
        st.rerun(scope="app")


def render_coluna(titulo: str, pedidos: list[Order]) -> None:
    st.subheader(f"{titulo} ({len(pedidos)})")
    for pedido in pedidos:
        acao = render_order_card(pedido)
        if acao:
            aplicar_acao(pedido, acao)


@st.fragment(run_every=REFRESH_SECONDS if atualizar_sozinho else None)
def render_fila() -> None:
    try:
        pedidos = service.list_queue(evento.id)
    except AppError as exc:
        show_error(exc)
        return

    if not pedidos:
        st.success("Nenhum pedido na fila.", icon=":material/check_circle:")
        return

    visiveis = render_order_filters(pedidos, key_prefix="fila")
    if not visiveis:
        st.info("Nenhum pedido corresponde ao filtro.")
        return

    coluna_espera, coluna_producao = st.columns(2)
    with coluna_espera:
        render_coluna(
            "Em espera",
            [o for o in visiveis if o.order_status is OrderStatus.EM_ESPERA],
        )
    with coluna_producao:
        render_coluna(
            "Em producao",
            [o for o in visiveis if o.order_status is OrderStatus.EM_PRODUCAO],
        )


render_fila()
