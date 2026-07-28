"""Testes das regras de negocio de Produtos, sem tocar no banco."""
from __future__ import annotations

from decimal import Decimal

import pytest

from app.core.exceptions import NotFoundError, ValidationError
from app.models.product import Product
from app.services.product_service import ProductService


class FakeProductRepository:
    def __init__(self, products: list[Product] | None = None) -> None:
        self.products = products or []

    def list_all(self) -> list[Product]:
        return self.products

    def list_active(self) -> list[Product]:
        return [p for p in self.products if p.is_active]

    def get_by_id(self, product_id: str) -> Product | None:
        return next((p for p in self.products if p.id == product_id), None)

    def find_by_name(self, name: str) -> Product | None:
        alvo = name.strip().lower()
        return next((p for p in self.products if p.name.lower() == alvo), None)

    def create(self, product: Product) -> Product:
        product.id = f"id-{len(self.products) + 1}"
        self.products.append(product)
        return product

    def update(self, product_id: str, data: dict) -> Product:
        atual = self.get_by_id(product_id)
        assert atual is not None
        atualizado = Product.from_dict({"id": atual.id, **atual.to_dict(), **data})
        self.products[self.products.index(atual)] = atualizado
        return atualizado


def build_service(products: list[Product] | None = None) -> ProductService:
    return ProductService(repository=FakeProductRepository(products))  # type: ignore[arg-type]


def test_cria_produto_valido():
    service = build_service()
    produto = service.create("  Cafe  ", "Bebidas", "3.5")
    assert produto.name == "Cafe"
    assert produto.price == Decimal("3.50")
    assert produto.is_active is True


def test_recusa_preco_zero():
    with pytest.raises(ValidationError):
        build_service().create("Cafe", "Bebidas", 0)


def test_recusa_nome_curto():
    with pytest.raises(ValidationError):
        build_service().create("A", "Bebidas", 5)


def test_recusa_nome_duplicado_ignorando_maiusculas():
    service = build_service([Product(id="id-1", name="Cafe", price=Decimal("3.00"))])
    with pytest.raises(ValidationError):
        service.create("cafe", "Bebidas", 4)


def test_permite_manter_o_proprio_nome_na_edicao():
    service = build_service([Product(id="id-1", name="Cafe", price=Decimal("3.00"))])
    atualizado = service.update("id-1", "Cafe", "Bebidas", "4.00")
    assert atualizado.price == Decimal("4.00")


def test_desativar_nao_remove_o_produto():
    service = build_service([Product(id="id-1", name="Cafe", price=Decimal("3.00"))])
    service.set_active("id-1", False)
    assert service.list_all()[0].is_active is False
    assert service.list_menu() == []


def test_produto_inexistente():
    with pytest.raises(NotFoundError):
        build_service().get("id-999")
