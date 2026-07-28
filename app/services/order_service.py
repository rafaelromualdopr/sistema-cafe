"""Regras de negocio de Pedidos."""
from __future__ import annotations

from app.core.exceptions import ValidationError
from app.models.order import OrderRequest, OrderSummary
from app.repositories.event_repository import EventRepository
from app.repositories.order_repository import OrderRepository


class OrderService:
    def __init__(
        self,
        repository: OrderRepository | None = None,
        event_repository: EventRepository | None = None,
    ) -> None:
        self._repository = repository or OrderRepository()
        self._event_repository = event_repository or EventRepository()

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
