"""Regras de negocio de Pedidos."""
from __future__ import annotations

from decimal import Decimal
from typing import Sequence

from app.core.exceptions import NotFoundError, ValidationError
from app.models.enums import (
    ACTIVE_STATUSES,
    NEXT_STATUS,
    PREVIOUS_STATUS,
    OrderStatus,
    PaymentStatus,
)
from app.models.order import Order, OrderRequest, OrderSummary
from app.repositories.event_repository import EventRepository
from app.repositories.order_repository import OrderRepository

_CONFLITO = (
    "Outra pessoa alterou este pedido agora. A tela foi atualizada, confira antes de repetir."
)


class OrderService:
    def __init__(
        self,
        repository: OrderRepository | None = None,
        event_repository: EventRepository | None = None,
    ) -> None:
        self._repository = repository or OrderRepository()
        self._event_repository = event_repository or EventRepository()

    # ------------------------------------------------------------------ cliente
    def is_accepting_orders(self) -> bool:
        return self._event_repository.get_open() is not None

    def place_order(self, request: OrderRequest) -> OrderSummary:
        """Valida o pedido aqui para dar mensagem clara antes de ir ao banco.

        A funcao create_order revalida do lado do servidor: evento aberto, produto
        ativo e preco vigente. Esta checagem e conveniencia, nao a garantia.
        """
        request.validate()
        if not self.is_accepting_orders():
            raise ValidationError("Nenhum evento aberto no momento. Procure a equipe.")
        return self._repository.create(request)

    # ------------------------------------------------------------------ producao
    def list_by_event(
        self, event_id: str, statuses: Sequence[OrderStatus] | None = None
    ) -> list[Order]:
        return self._repository.list_by_event(event_id, statuses)

    def list_queue(self, event_id: str) -> list[Order]:
        """Pedidos que ainda ocupam a cozinha."""
        return self._repository.list_by_event(event_id, ACTIVE_STATUSES)

    def advance(self, order: Order) -> Order:
        proximo = NEXT_STATUS.get(order.order_status)
        if proximo is None:
            raise ValidationError(
                f"Pedido {order.order_number} ja esta {order.order_status.label.lower()}."
            )
        return self._change_status(order, proximo)

    def revert(self, order: Order) -> Order:
        anterior = PREVIOUS_STATUS.get(order.order_status)
        if anterior is None:
            raise ValidationError(f"Nao ha etapa anterior para o pedido {order.order_number}.")
        return self._change_status(order, anterior)

    def cancel(self, order: Order) -> Order:
        if order.order_status is OrderStatus.CANCELADO:
            raise ValidationError(f"Pedido {order.order_number} ja esta cancelado.")
        if order.payment_status is PaymentStatus.PAGO:
            raise ValidationError(
                f"Pedido {order.order_number} ja foi pago. Estorne o pagamento antes de cancelar."
            )
        return self._change_status(order, OrderStatus.CANCELADO)

    # ---------------------------------------------------------------- pagamento
    def mark_as_paid(self, order: Order) -> Order:
        if order.payment_status is PaymentStatus.PAGO:
            raise ValidationError(f"Pedido {order.order_number} ja esta pago.")
        if order.order_status is OrderStatus.CANCELADO:
            raise ValidationError("Pedido cancelado nao pode receber pagamento.")
        return self._change_payment(order, PaymentStatus.PAGO)

    def revert_payment(self, order: Order) -> Order:
        if order.payment_status is PaymentStatus.PENDENTE:
            raise ValidationError(f"Pedido {order.order_number} nao esta pago.")
        return self._change_payment(order, PaymentStatus.PENDENTE)

    def total_received(self, orders: Sequence[Order]) -> Decimal:
        return sum(
            (order.total for order in orders if order.payment_status is PaymentStatus.PAGO),
            Decimal("0.00"),
        )

    def total_pending(self, orders: Sequence[Order]) -> Decimal:
        return sum(
            (
                order.total
                for order in orders
                if order.payment_status is PaymentStatus.PENDENTE
                and order.order_status is not OrderStatus.CANCELADO
            ),
            Decimal("0.00"),
        )

    # ------------------------------------------------------------------ internos
    def _change_status(self, order: Order, new_status: OrderStatus) -> Order:
        atualizado = self._repository.change_status(order.id, order.order_status, new_status)
        if atualizado is None:
            raise ValidationError(_CONFLITO)
        return atualizado

    def _change_payment(self, order: Order, new_status: PaymentStatus) -> Order:
        atualizado = self._repository.change_payment(order.id, order.payment_status, new_status)
        if atualizado is None:
            raise ValidationError(_CONFLITO)
        return atualizado

    def get(self, order_id: str) -> Order:
        order = self._repository.get_by_id(order_id)
        if order is None:
            raise NotFoundError("Pedido nao encontrado.")
        return order
