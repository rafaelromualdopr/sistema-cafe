"""Acesso aos pedidos.

A criacao passa pela funcao create_order do banco: pedido e itens precisam ser
gravados na mesma transacao, o que duas chamadas REST separadas nao garantem.
"""
from __future__ import annotations

from typing import Any

from app.core.exceptions import RepositoryError
from app.core.supabase import get_client
from app.models.order import OrderRequest, OrderSummary
from app.repositories.base_repository import BaseRepository


class OrderRepository(BaseRepository[OrderSummary]):
    table_name = "orders"

    def _to_model(self, row: dict[str, Any]) -> OrderSummary:
        return OrderSummary.from_dict(row)

    def create(self, request: OrderRequest) -> OrderSummary:
        rows = self._run(
            lambda: get_client().rpc("create_order", request.to_payload()).execute(),
            "Nao foi possivel registrar o pedido.",
        )
        if not rows:
            raise RepositoryError("O pedido nao foi registrado.")
        return self._to_model(rows[0])
