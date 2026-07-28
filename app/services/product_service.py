"""Regras de negocio de Produtos."""
from __future__ import annotations

from decimal import Decimal

from app.core.exceptions import NotFoundError, ValidationError
from app.models.product import Product
from app.repositories.product_repository import ProductRepository


class ProductService:
    def __init__(self, repository: ProductRepository | None = None) -> None:
        self._repository = repository or ProductRepository()

    def list_all(self) -> list[Product]:
        return self._repository.list_all()

    def list_menu(self) -> list[Product]:
        """Produtos visiveis para o cliente."""
        return self._repository.list_active()

    def get(self, product_id: str) -> Product:
        product = self._repository.get_by_id(product_id)
        if product is None:
            raise NotFoundError("Produto nao encontrado.")
        return product

    def create(self, name: str, category: str, price: Decimal | float | str) -> Product:
        product = Product(name=name, category=category, price=price)
        product.validate()
        self._ensure_name_is_available(product.name)
        return self._repository.create(product)

    def update(
        self, product_id: str, name: str, category: str, price: Decimal | float | str
    ) -> Product:
        atual = self.get(product_id)
        product = Product(
            id=atual.id, name=name, category=category, price=price, is_active=atual.is_active
        )
        product.validate()
        self._ensure_name_is_available(product.name, ignore_id=product_id)
        return self._repository.update(product_id, product.to_dict())

    def set_active(self, product_id: str, is_active: bool) -> Product:
        """Produto nunca e excluido: pedidos antigos dependem do registro."""
        self.get(product_id)
        return self._repository.update(product_id, {"is_active": is_active})

    def _ensure_name_is_available(self, name: str, ignore_id: str | None = None) -> None:
        existente = self._repository.find_by_name(name)
        if existente is not None and existente.id != ignore_id:
            raise ValidationError(f"Ja existe um produto chamado '{existente.name}'.")
