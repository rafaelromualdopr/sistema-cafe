"""Cartao de pedido, reutilizado na fila da Producao e na tela de Pagamentos.

O cartao apenas informa qual botao foi apertado. Quem decide o que fazer com
isso e a pagina, que chama o service. Assim o mesmo cartao serve para telas com
acoes diferentes.
"""
from __future__ import annotations

from enum import Enum

import streamlit as st

from app.models.enums import OrderStatus, PaymentStatus
from app.models.order import Order
from app.utils.formatters import format_brl, format_elapsed, format_time


class OrderAction(str, Enum):
    ADVANCE = "advance"
    REVERT = "revert"
    CANCEL = "cancel"
    PAY = "pay"
    UNPAY = "unpay"


QUEUE_ACTIONS: tuple[OrderAction, ...] = (
    OrderAction.ADVANCE,
    OrderAction.REVERT,
    OrderAction.CANCEL,
)
PAYMENT_ACTIONS: tuple[OrderAction, ...] = (OrderAction.PAY, OrderAction.UNPAY)

_ADVANCE_LABELS: dict[OrderStatus, str] = {
    OrderStatus.EM_ESPERA: "Iniciar",
    OrderStatus.EM_PRODUCAO: "Entregar",
}


def render_order_card(
    order: Order, actions: tuple[OrderAction, ...] = QUEUE_ACTIONS
) -> OrderAction | None:
    """Desenha o pedido e devolve a acao escolhida, ou None se nada foi apertado."""
    with st.container(border=True):
        _render_body(order)
        return _render_actions(order, actions)


def _render_body(order: Order) -> None:
    cabecalho, horario = st.columns([3, 1], vertical_alignment="center")
    cabecalho.markdown(f"### {order.order_number} - {order.customer_name}")
    horario.caption(f"{format_time(order.created_at)}  \n{format_elapsed(order.created_at)}")

    st.caption(f"{order.team} - Sala {order.room}")

    for item in order.items:
        st.write(f"{item.quantity}x {item.product_name}")

    if order.notes:
        st.warning(order.notes, icon=":material/edit_note:")

    valor, situacao = st.columns(2, vertical_alignment="center")
    valor.write(f"**{format_brl(order.total)}**")
    if order.payment_status is PaymentStatus.PAGO:
        situacao.success("Pago", icon=":material/paid:")
    else:
        situacao.caption("Pagamento pendente")


def _render_actions(order: Order, actions: tuple[OrderAction, ...]) -> OrderAction | None:
    disponiveis = [acao for acao in actions if _is_available(order, acao)]
    if not disponiveis:
        return None

    escolhida: OrderAction | None = None
    for coluna, acao in zip(st.columns(len(disponiveis)), disponiveis):
        with coluna:
            if _render_action_button(order, acao):
                escolhida = acao
    return escolhida


def _is_available(order: Order, action: OrderAction) -> bool:
    if action is OrderAction.ADVANCE:
        return order.order_status in _ADVANCE_LABELS
    if action is OrderAction.REVERT:
        return order.order_status is OrderStatus.EM_PRODUCAO
    if action is OrderAction.CANCEL:
        return order.is_active and order.payment_status is PaymentStatus.PENDENTE
    if action is OrderAction.PAY:
        # Vale para pedido finalizado tambem: o pagamento e na entrega, entao e
        # justamente quando ele sai da fila que se cobra. So cancelado nao paga.
        return (
            order.payment_status is PaymentStatus.PENDENTE
            and order.order_status is not OrderStatus.CANCELADO
        )
    if action is OrderAction.UNPAY:
        return order.payment_status is PaymentStatus.PAGO
    return False


def _render_action_button(order: Order, action: OrderAction) -> bool:
    chave = f"{action.value}_{order.id}"

    if action is OrderAction.ADVANCE:
        rotulo = _ADVANCE_LABELS[order.order_status]
        return st.button(rotulo, key=chave, type="primary", use_container_width=True)

    if action is OrderAction.REVERT:
        return st.button("Voltar", key=chave, use_container_width=True)

    if action is OrderAction.PAY:
        return st.button("Receber", key=chave, type="primary", use_container_width=True)

    # Cancelar e estornar ficam atras de confirmacao: um toque errado apagaria o
    # pedido de alguem que ja esta esperando, ou sumiria com dinheiro do caixa.
    rotulo, pergunta = (
        ("Cancelar", f"Cancelar o pedido {order.order_number} de {order.customer_name}?")
        if action is OrderAction.CANCEL
        else ("Estornar", f"Estornar o pagamento do pedido {order.order_number}?")
    )
    with st.popover(rotulo, use_container_width=True):
        st.write(pergunta)
        return st.button("Confirmar", key=f"confirmar_{chave}", type="primary")
