"""Regras de negocio de Eventos."""
from __future__ import annotations

from datetime import date

from app.core.exceptions import NotFoundError, ValidationError
from app.models.event import Event
from app.repositories.event_repository import EventRepository


class EventService:
    def __init__(self, repository: EventRepository | None = None) -> None:
        self._repository = repository or EventRepository()

    def get_open(self) -> Event | None:
        """Evento que esta recebendo pedidos, ou None se nenhum estiver aberto."""
        return self._repository.get_open()

    def list_all(self) -> list[Event]:
        return self._repository.list_all()

    def open_new(self, name: str, event_date: date) -> Event:
        self._ensure_no_open_event()
        event = Event(name=name, event_date=event_date, is_open=True)
        event.validate()
        return self._repository.create(event)

    def close(self, event_id: str) -> Event:
        """Fecha o evento. Pedidos ja feitos permanecem para cobranca e relatorios."""
        self._get(event_id)
        return self._repository.set_open(event_id, False)

    def reopen(self, event_id: str) -> Event:
        self._get(event_id)
        self._ensure_no_open_event()
        return self._repository.set_open(event_id, True)

    def _get(self, event_id: str) -> Event:
        event = self._repository.get_by_id(event_id)
        if event is None:
            raise NotFoundError("Evento nao encontrado.")
        return event

    def _ensure_no_open_event(self) -> None:
        """Apenas um evento aberto por vez: senao o pedido cai no evento errado."""
        aberto = self._repository.get_open()
        if aberto is not None:
            raise ValidationError(
                f"O evento '{aberto.name}' esta aberto. Feche-o antes de abrir outro."
            )
