"""Regras de negocio de Pedidos, sem tocar no banco."""
from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from app.core.exceptions import ValidationError
from app.models.event import Event
from app.models.order import OrderRequest, OrderSummary
from app.services.order_service import OrderService


class FakeOrderRepository:
    def __init__(self) -> None:
        self.recebidos: list[OrderRequest] = []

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
