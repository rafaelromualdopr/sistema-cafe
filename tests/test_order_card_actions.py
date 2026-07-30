"""Quais botoes cada pedido mostra.

Regra de tela, mas testada: o botao de receber ja sumiu uma vez justamente nos
pedidos entregues, que sao os que precisam ser cobrados.
"""
from __future__ import annotations

from decimal import Decimal

import pytest

from app.components.order_card import OrderAction, _is_available
from app.models.enums import OrderStatus, PaymentStatus
from app.models.order import Order


def build_order(status: OrderStatus, pagamento: PaymentStatus) -> Order:
    return Order(
        id="ped-1",
        event_id="ev-1",
        order_number=1,
        customer_name="Rafael",
        team="Cafezinho",
        room="Sala 2",
        order_status=status,
        payment_status=pagamento,
        total=Decimal("10.00"),
        items=(),
    )


@pytest.mark.parametrize(
    "status",
    [OrderStatus.EM_ESPERA, OrderStatus.EM_PRODUCAO, OrderStatus.FINALIZADO],
)
def test_receber_aparece_em_qualquer_pedido_pendente(status):
    pedido = build_order(status, PaymentStatus.PENDENTE)
    assert _is_available(pedido, OrderAction.PAY) is True


def test_receber_nao_aparece_em_pedido_cancelado():
    pedido = build_order(OrderStatus.CANCELADO, PaymentStatus.PENDENTE)
    assert _is_available(pedido, OrderAction.PAY) is False


def test_receber_nao_aparece_em_pedido_ja_pago():
    pedido = build_order(OrderStatus.FINALIZADO, PaymentStatus.PAGO)
    assert _is_available(pedido, OrderAction.PAY) is False


def test_estornar_aparece_apenas_em_pedido_pago():
    pago = build_order(OrderStatus.FINALIZADO, PaymentStatus.PAGO)
    pendente = build_order(OrderStatus.FINALIZADO, PaymentStatus.PENDENTE)
    assert _is_available(pago, OrderAction.UNPAY) is True
    assert _is_available(pendente, OrderAction.UNPAY) is False


def test_cancelar_some_depois_de_entregue_ou_pago():
    entregue = build_order(OrderStatus.FINALIZADO, PaymentStatus.PENDENTE)
    pago = build_order(OrderStatus.EM_ESPERA, PaymentStatus.PAGO)
    na_fila = build_order(OrderStatus.EM_ESPERA, PaymentStatus.PENDENTE)
    assert _is_available(entregue, OrderAction.CANCEL) is False
    assert _is_available(pago, OrderAction.CANCEL) is False
    assert _is_available(na_fila, OrderAction.CANCEL) is True


def test_avancar_some_em_pedido_finalizado():
    pedido = build_order(OrderStatus.FINALIZADO, PaymentStatus.PENDENTE)
    assert _is_available(pedido, OrderAction.ADVANCE) is False
