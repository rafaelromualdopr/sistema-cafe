"""Acesso a tabela events."""
from __future__ import annotations

from typing import Any

from app.core.exceptions import RepositoryError
from app.models.event import Event
from app.repositories.base_repository import BaseRepository


class EventRepository(BaseRepository[Event]):
    table_name = "events"

    def _to_model(self, row: dict[str, Any]) -> Event:
        return Event.from_dict(row)

    def get_open(self) -> Event | None:
        rows = self._run(
            lambda: self._table().select("*").eq("is_open", True).limit(1).execute(),
            "Nao foi possivel verificar o evento aberto.",
        )
        return self._first(rows)

    def list_all(self) -> list[Event]:
        rows = self._run(
            lambda: self._table().select("*").order("event_date", desc=True).execute(),
            "Nao foi possivel carregar os eventos.",
        )
        return self._models(rows)

    def get_by_id(self, event_id: str) -> Event | None:
        rows = self._run(
            lambda: self._table().select("*").eq("id", event_id).limit(1).execute(),
            "Nao foi possivel carregar o evento.",
        )
        return self._first(rows)

    def create(self, event: Event) -> Event:
        rows = self._run(
            lambda: self._table().insert(event.to_dict()).execute(),
            "Nao foi possivel abrir o evento.",
        )
        criado = self._first(rows)
        if criado is None:
            raise RepositoryError("O evento nao foi criado.")
        return criado

    def set_open(self, event_id: str, is_open: bool) -> Event:
        rows = self._run(
            lambda: self._table().update({"is_open": is_open}).eq("id", event_id).execute(),
            "Nao foi possivel alterar a situacao do evento.",
        )
        atualizado = self._first(rows)
        if atualizado is None:
            raise RepositoryError("O evento nao foi atualizado.")
        return atualizado
