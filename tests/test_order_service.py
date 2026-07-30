"""Regras de negocio de Pedidos, sem tocar no banco."""
from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from app.core.exceptions import ValidationError
from app.models.event import Event
from app.models.enums import OrderStatus, PaymentStatus
from app.models.order import Order, OrderRequest, OrderSummary
from app.services.order_service import OrderService


class FakeOrderRepository:
    def __init__(self, orders: list[Order] | None = None) -> None:
        self.recebidos: list[OrderRequest] = []
        self.orders = orders or []

    def list_by_event(self, event_id, statuses=None):
        return [
            o for o in self.orders
            if o.event_id == event_id and (statuses is None or o.order_status in statuses)
        ]

    def get_by_id(self, order_id):
        return next((o for o in self.orders if o.id == order_id), None)

    def change_status(self, order_id, expected, new_status):
        atual = self.get_by_id(order_id)
        if atual is None or atual.order_status is not expected:
            return None
        atualizado = replace(atual, order_status=new_status)
        self.orders[self.orders.index(atual)] = atualizado
        return atualizado

    def change_payment(self, order_id, expected, new_status):
        atual = self.get_by_id(order_id)
        if atual is None or atual.payment_status is not expected:
            return None
        atualizado = replace(atual, payment_status=new_status)
        self.orders[self.orders.index(atual)] = atualizado
        return atualizado

    def create(self, request: OrderRequest) -> OrderSummary:
        self.recebidos.append(request)
        return OrderSummary(
            id="ped-1",
            order_number=len(self.recebidos),
            customer_name=request.customer_name.strip(),
            team=request.team,
            room=request.room,
            total=Decimal("10.00"),
            items=(),
        )


class FakeEventRepository:
    def __init__(self, aberto: bool) -> None:
        self.aberto = aberto

    def get_open(self) -> Event | None:
        if not self.aberto:
            return None
        return Event(id="ev-1", name="Culto", event_date=date(2026, 7, 26), is_open=True)


def build_service(evento_aberto: bool = True) -> tuple[OrderService, FakeOrderRepository]:
    repo = FakeOrderRepository()
    service = OrderService(
        repository=repo,  # type: ignore[arg-type]
        event_repository=FakeEventRepository(evento_aberto),  # type: ignore[arg-type]
    )
    return service, repo


def pedido_valido(**alteracoes) -> OrderRequest:
    dados = {
        "customer_name": "Rafael",
        "team": "Louvor",
        "room": "Sala 2",
        "items": {"prod-1": 2},
    }
    dados.update(alteracoes)
    return OrderRequest(**dados)  # type: ignore[arg-type]


def test_registra_pedido():
    service, repo = build_service()
    resumo = service.place_order(pedido_valido())
    assert resumo.order_number == 1
    assert repo.recebidos[0].items == {"prod-1": 2}


def test_recusa_sem_evento_aberto():
    service, repo = build_service(evento_aberto=False)
    with pytest.raises(ValidationError, match="evento"):
        service.place_order(pedido_valido())
    assert repo.recebidos == []


def test_recusa_carrinho_vazio():
    service, _ = build_service()
    with pytest.raises(ValidationError):
        service.place_order(pedido_valido(items={}))


def test_recusa_sem_nome():
    service, _ = build_service()
    with pytest.raises(ValidationError):
        service.place_order(pedido_valido(customer_name=" "))


def test_recusa_sem_equipe():
    service, _ = build_service()
    with pytest.raises(ValidationError):
        service.place_order(pedido_valido(team=""))


def test_recusa_sem_sala():
    service, _ = build_service()
    with pytest.raises(ValidationError):
        service.place_order(pedido_valido(room=""))


def test_recusa_quantidade_invalida():
    service, _ = build_service()
    with pytest.raises(ValidationError):
        service.place_order(pedido_valido(items={"prod-1": 0}))


def test_payload_para_o_banco():
    payload = pedido_valido(notes="  sem acucar  ").to_payload()
    assert payload["p_items"] == [{"product_id": "prod-1", "quantity": 2}]
    assert payload["p_notes"] == "sem acucar"


def test_payload_sem_observacao():
    assert pedido_valido(notes="   ").to_payload()["p_notes"] is None


# ---------------------------------------------------------------------------
# Fila da Producao
# ---------------------------------------------------------------------------


def build_order(
    numero: int = 1,
    status: OrderStatus = OrderStatus.EM_ESPERA,
    pagamento: PaymentStatus = PaymentStatus.PENDENTE,
) -> Order:
    return Order(
        id=f"ped-{numero}",
        event_id="ev-1",
        order_number=numero,
        customer_name="Rafael",
        team="Cafezinho",
        room="Sala 2",
        order_status=status,
        payment_status=pagamento,
        total=Decimal("10.00"),
        items=(),
    )


def build_queue_service(orders: list[Order]) -> tuple[OrderService, FakeOrderRepository]:
    repo = FakeOrderRepository(orders)
    service = OrderService(
        repository=repo,  # type: ignore[arg-type]
        event_repository=FakeEventRepository(True),  # type: ignore[arg-type]
    )
    return service, repo


def test_avanca_da_espera_para_producao():
    pedido = build_order()
    service, _ = build_queue_service([pedido])
    assert service.advance(pedido).order_status is OrderStatus.EM_PRODUCAO


def test_avanca_de_producao_para_finalizado():
    pedido = build_order(status=OrderStatus.EM_PRODUCAO)
    service, _ = build_queue_service([pedido])
    assert service.advance(pedido).order_status is OrderStatus.FINALIZADO


def test_nao_avanca_pedido_finalizado():
    pedido = build_order(status=OrderStatus.FINALIZADO)
    service, _ = build_queue_service([pedido])
    with pytest.raises(ValidationError):
        service.advance(pedido)


def test_desfaz_um_passo():
    pedido = build_order(status=OrderStatus.EM_PRODUCAO)
    service, _ = build_queue_service([pedido])
    assert service.revert(pedido).order_status is OrderStatus.EM_ESPERA


def test_nao_desfaz_pedido_em_espera():
    pedido = build_order()
    service, _ = build_queue_service([pedido])
    with pytest.raises(ValidationError):
        service.revert(pedido)


def test_cancela_pedido_pendente():
    pedido = build_order()
    service, _ = build_queue_service([pedido])
    assert service.cancel(pedido).order_status is OrderStatus.CANCELADO


def test_nao_cancela_pedido_pago():
    pedido = build_order(pagamento=PaymentStatus.PAGO)
    service, _ = build_queue_service([pedido])
    with pytest.raises(ValidationError, match="pago"):
        service.cancel(pedido)


def test_marca_como_pago():
    pedido = build_order(status=OrderStatus.FINALIZADO)
    service, _ = build_queue_service([pedido])
    assert service.mark_as_paid(pedido).payment_status is PaymentStatus.PAGO


def test_nao_paga_pedido_cancelado():
    pedido = build_order(status=OrderStatus.CANCELADO)
    service, _ = build_queue_service([pedido])
    with pytest.raises(ValidationError):
        service.mark_as_paid(pedido)


def test_estorna_pagamento():
    pedido = build_order(pagamento=PaymentStatus.PAGO)
    service, _ = build_queue_service([pedido])
    assert service.revert_payment(pedido).payment_status is PaymentStatus.PENDENTE


def test_detecta_alteracao_simultanea():
    """Outra pessoa avancou o pedido antes: a acao nao pode passar silenciosamente."""
    pedido = build_order()
    service, repo = build_queue_service([pedido])
    service.advance(pedido)  # alguem avancou
    with pytest.raises(ValidationError, match="Outra pessoa"):
        service.advance(pedido)  # tela desatualizada tenta de novo


def test_fila_ignora_finalizados_e_cancelados():
    orders = [
        build_order(1),
        build_order(2, status=OrderStatus.EM_PRODUCAO),
        build_order(3, status=OrderStatus.FINALIZADO),
        build_order(4, status=OrderStatus.CANCELADO),
    ]
    service, _ = build_queue_service(orders)
    assert [o.order_number for o in service.list_queue("ev-1")] == [1, 2]


def test_totais_do_evento():
    orders = [
        build_order(1, pagamento=PaymentStatus.PAGO),
        build_order(2, pagamento=PaymentStatus.PAGO),
        build_order(3),
        build_order(4, status=OrderStatus.CANCELADO),
    ]
    service, _ = build_queue_service(orders)
    assert service.total_received(orders) == Decimal("20.00")
    assert service.total_pending(orders) == Decimal("10.00")
