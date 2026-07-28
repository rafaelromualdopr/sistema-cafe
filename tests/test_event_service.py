"""Regras de negocio de Eventos, sem tocar no banco."""
from __future__ import annotations

from datetime import date

import pytest

from app.core.exceptions import NotFoundError, ValidationError
from app.models.event import Event
from app.services.event_service import EventService


class FakeEventRepository:
    def __init__(self, events: list[Event] | None = None) -> None:
        self.events = events or []

    def get_open(self) -> Event | None:
        return next((e for e in self.events if e.is_open), None)

    def list_all(self) -> list[Event]:
        return self.events

    def get_by_id(self, event_id: str) -> Event | None:
        return next((e for e in self.events if e.id == event_id), None)

    def create(self, event: Event) -> Event:
        event.id = f"ev-{len(self.events) + 1}"
        self.events.append(event)
        return event

    def set_open(self, event_id: str, is_open: bool) -> Event:
        event = self.get_by_id(event_id)
        assert event is not None
        event.is_open = is_open
        return event


def build_service(events: list[Event] | None = None) -> EventService:
    return EventService(repository=FakeEventRepository(events))  # type: ignore[arg-type]


def evento_aberto() -> Event:
    return Event(id="ev-1", name="Culto", event_date=date(2026, 7, 26), is_open=True)


def test_abre_evento():
    service = build_service()
    evento = service.open_new("Culto de domingo", date(2026, 8, 2))
    assert evento.is_open is True
    assert service.get_open() is evento


def test_recusa_segundo_evento_aberto():
    service = build_service([evento_aberto()])
    with pytest.raises(ValidationError, match="Culto"):
        service.open_new("Outro culto", date(2026, 8, 2))


def test_recusa_nome_curto():
    with pytest.raises(ValidationError):
        build_service().open_new("A", date(2026, 8, 2))


def test_fecha_evento_e_libera_novo():
    service = build_service([evento_aberto()])
    service.close("ev-1")
    assert service.get_open() is None
    service.open_new("Culto da noite", date(2026, 8, 2))


def test_recusa_reabrir_com_outro_aberto():
    fechado = Event(id="ev-2", name="Antigo", event_date=date(2026, 7, 1), is_open=False)
    service = build_service([evento_aberto(), fechado])
    with pytest.raises(ValidationError):
        service.reopen("ev-2")


def test_evento_inexistente():
    with pytest.raises(NotFoundError):
        build_service().close("ev-999")
