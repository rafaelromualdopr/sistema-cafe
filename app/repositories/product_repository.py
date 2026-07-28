"""Acesso a tabela products. Sem regra de negocio."""
from __future__ import annotations

from typing import Any

from app.core.exceptions import RepositoryError
from app.models.product import Product
from app.repositories.base_repository import BaseRepository


class ProductRepository(BaseRepository[Product]):
    table_name = "products"

    def _to_model(self, row: dict[str, Any]) -> Product:
        return Product.from_dict(row)

    def list_all(self) -> list[Product]:
        rows = self._run(
            lambda: self._table().select("*").order("category").order("name").execute(),
            "Nao foi possivel carregar os produtos.",
        )
        return self._models(rows)

    def list_active(self) -> list[Product]:
        rows = self._run(
            lambda: self._table()
            .select("*")
            .eq("is_active", True)
            .order("category")
            .order("name")
            .execute(),
            "Nao foi possivel carregar o cardapio.",
        )
        return self._models(rows)

    def get_by_id(self, product_id: str) -> Product | None:
        rows = self._run(
            lambda: self._table().select("*").eq("id", product_id).limit(1).execute(),
            "Nao foi possivel carregar o produto.",
        )
        return self._first(rows)

    def find_by_name(self, name: str) -> Product | None:
        """Busca sem diferenciar maiusculas, espelhando o indice unico do banco."""
        alvo = name.strip().replace("%", r"\%").replace("_", r"\_")
        rows = self._run(
            lambda: self._table().select("*").ilike("name", alvo).limit(1).execute(),
            "Nao foi possivel verificar o nome do produto.",
        )
        return self._first(rows)

    def create(self, product: Product) -> Product:
        rows = self._run(
            lambda: self._table().insert(product.to_dict()).execute(),
            "Nao foi possivel cadastrar o produto.",
        )
        created = self._first(rows)
        if created is None:
            raise RepositoryError("O produto nao foi cadastrado.")
        return created

    def update(self, product_id: str, data: dict[str, Any]) -> Product:
        rows = self._run(
            lambda: self._table().update(data).eq("id", product_id).execute(),
            "Nao foi possivel atualizar o produto.",
        )
        updated = self._first(rows)
        if updated is None:
            raise RepositoryError("O produto nao foi atualizado.")
        return updated
