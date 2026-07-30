"""Acesso aos pedidos.

A criacao passa pela funcao create_order do banco: pedido e itens precisam ser
gravados na mesma transacao, o que duas chamadas REST separadas nao garantem.
"""
from __future__ import annotations

from typing import Any, Sequence

from app.core.exceptions import RepositoryError
from app.core.supabase import get_client
from app.models.enums import OrderStatus, PaymentStatus
from app.models.order import Order, OrderRequest, OrderSummary
from app.repositories.base_repository import BaseRepository

_SELECT_WITH_ITEMS = "*, order_items(*)"


class OrderRepository(BaseRepository[Order]):
    table_name = "orders"

    def _to_model(self, row: dict[str, Any]) -> Order:
        return Order.from_dict(row)

    def create(self, request: OrderRequest) -> OrderSummary:
        rows = self._run(
            lambda: get_client().rpc("create_order", request.to_payload()).execute(),
            "Nao foi possivel registrar o pedido.",
        )
        if not rows:
            raise RepositoryError("O pedido nao foi registrado.")
        return OrderSummary.from_dict(rows[0])

    def list_by_event(
        self, event_id: str, statuses: Sequence[OrderStatus] | None = None
    ) -> list[Order]:
        def consultar():
            query = (
                self._table()
                .select(_SELECT_WITH_ITEMS)
                .eq("event_id", event_id)
                .order("order_number")
            )
            if statuses:
                query = query.in_("order_status", [status.value for status in statuses])
            return query.execute()

        return self._models(self._run(consultar, "Nao foi possivel carregar os pedidos."))

    def get_by_id(self, order_id: str) -> Order | None:
        rows = self._run(
            lambda: self._table().select(_SELECT_WITH_ITEMS).eq("id", order_id).limit(1).execute(),
            "Nao foi possivel carregar o pedido.",
        )
        return self._first(rows)

    def change_status(
        self, order_id: str, expected: OrderStatus, new_status: OrderStatus
    ) -> Order | None:
        """Only altera se a situacao ainda for a esperada.

        Duas pessoas mexem na fila ao mesmo tempo; sem essa condicao, a segunda
        sobrescreveria a acao da primeira sem ninguem perceber.
        Devolve None quando outra pessoa mudou o pedido antes.
        """
        rows = self._run(
            lambda: self._table()
            .update({"order_status": new_status.value})
            .eq("id", order_id)
            .eq("order_status", expected.value)
            .execute(),
            "Nao foi possivel atualizar a situacao do pedido.",
        )
        return self._first(rows)

    def change_payment(
        self, order_id: str, expected: PaymentStatus, new_status: PaymentStatus
    ) -> Order | None:
        rows = self._run(
            lambda: self._table()
            .update({"payment_status": new_status.value})
            .eq("id", order_id)
            .eq("payment_status", expected.value)
            .execute(),
            "Nao foi possivel atualizar o pagamento.",
        )
        return self._first(rows)
