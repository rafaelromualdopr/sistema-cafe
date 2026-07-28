"""Base comum dos repositorios. Concentra o tratamento de erro do Supabase."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Callable, Generic, TypeVar

from app.core.exceptions import AppError, RepositoryError, ValidationError
from app.core.supabase import get_client

# Codigo que o Postgres devolve para "raise exception" dentro de uma funcao.
# Sao as mensagens escritas por nos no schema.sql, entao podem ser exibidas ao usuario.
_POSTGRES_RAISE_EXCEPTION = "P0001"

T = TypeVar("T")


class BaseRepository(ABC, Generic[T]):
    table_name: str

    @abstractmethod
    def _to_model(self, row: dict[str, Any]) -> T:
        """Converte uma linha do banco na entidade correspondente."""

    def _table(self):
        return get_client().table(self.table_name)

    @staticmethod
    def _run(operation: Callable[[], Any], mensagem_erro: str) -> list[dict[str, Any]]:
        """Executa a chamada ao Supabase e normaliza a resposta em lista de linhas."""
        try:
            response = operation()
        except AppError:
            raise
        except Exception as exc:  # noqa: BLE001 - a lib expoe varios tipos de erro
            regra_violada = getattr(exc, "code", None) == _POSTGRES_RAISE_EXCEPTION
            if regra_violada and getattr(exc, "message", None):
                raise ValidationError(str(exc.message)) from exc
            raise RepositoryError(mensagem_erro) from exc

        data = getattr(response, "data", None) or []
        return data if isinstance(data, list) else [data]

    def _models(self, rows: list[dict[str, Any]]) -> list[T]:
        return [self._to_model(row) for row in rows]

    def _first(self, rows: list[dict[str, Any]]) -> T | None:
        return self._to_model(rows[0]) if rows else None
