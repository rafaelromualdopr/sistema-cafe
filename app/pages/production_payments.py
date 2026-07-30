"""Producao > Pagamentos: cobranca na entrega e fechamento do caixa.

Separado da fila porque quem entrega e quem recebe costumam ser pessoas
diferentes, e porque a cobranca continua depois do evento fechado.
"""
from __future__ import annotations

import streamlit as st

from app.components.layout import page_header, render_flash, set_flash, show_error
from app.components.order_card import PAYMENT_ACTIONS, OrderAction, render_order_card
from app.components.order_filters import render_order_filters
from app.core.exceptions import AppError
from app.models.enums import OrderStatus, PaymentStatus
from app.models.event import Event
from app.models.order import Order
from app.services.event_service import EventService
from app.services.order_service import OrderService
from app.utils.formatters import format_brl

service = OrderService()

page_header("Pagamentos", "Pagamento na entrega.")
render_flash()

try:
    eventos = EventService().list_all()
except AppError as exc:
    show_error(exc)
    st.stop()

if not eventos:
    st.info("Nenhum evento cadastrado. Comece em Administracao > Evento.")
    st.stop()


def rotulo_do_evento(event: Event) -> str:
    situacao = "aberto" if event.is_open else "encerrado"
    return f"{event.name} - {event.event_date.strftime('%d/%m/%Y')} ({situacao})"


# Os eventos vem do mais recente para o mais antigo, e o aberto tem prioridade.
indice_padrao = next((i for i, event in enumerate(eventos) if event.is_open), 0)
evento = st.selectbox(
    "Evento", eventos, index=indice_padrao, format_func=rotulo_do_evento
)

try:
    pedidos = service.list_by_event(evento.id)
except AppError as exc:
    show_error(exc)
    st.stop()

if not pedidos:
    st.info("Nenhum pedido neste evento.")
    st.stop()

recebido = service.total_received(pedidos)
pendente = service.total_pending(pedidos)
em_aberto = [
    order
    for order in pedidos
    if order.payment_status is PaymentStatus.PENDENTE
    and order.order_status is not OrderStatus.CANCELADO
]

coluna_recebido, coluna_pendente, coluna_quantidade = st.columns(3)
coluna_recebido.metric("Recebido", format_brl(recebido))
coluna_pendente.metric("A receber", format_brl(pendente))
coluna_quantidade.metric("Pedidos em aberto", len(em_aberto))

st.divider()

mostrar_todos = st.toggle("Mostrar pedidos ja pagos e cancelados")
base = pedidos if mostrar_todos else em_aberto

if not base:
    st.success("Todos os pedidos foram pagos.", icon=":material/check_circle:")
    st.stop()

visiveis = render_order_filters(base, key_prefix="pagamentos")

if not visiveis:
    st.info("Nenhum pedido corresponde ao filtro.")
    st.stop()


def aplicar_acao(order: Order, action: OrderAction) -> None:
    acoes = {
        OrderAction.PAY: service.mark_as_paid,
        OrderAction.UNPAY: service.revert_payment,
    }
    try:
        atualizado = acoes[action](order)
    except AppError as exc:
        show_error(exc)
    else:
        situacao = atualizado.payment_status.label.lower()
        set_flash(f"Pedido {atualizado.order_number}: pagamento {situacao}.")
        st.rerun()


coluna_esquerda, coluna_direita = st.columns(2)
for indice, pedido in enumerate(visiveis):
    with coluna_esquerda if indice % 2 == 0 else coluna_direita:
        acao = render_order_card(pedido, actions=PAYMENT_ACTIONS)
        if acao:
            aplicar_acao(pedido, acao)
