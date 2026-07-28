"""Entidade Evento: escopo de tudo que acontece num encontro da igreja."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

from app.core.exceptions import ValidationError

NAME_MIN_LENGTH = 2
NAME_MAX_LENGTH = 80


@dataclass
class Event:
    name: str
    event_date: date
    is_open: bool = True
    last_order_number: int = 0
    id: str | None = None
    created_at: datetime | None = None

    def __post_init__(self) -> None:
        self.name = (self.name or "").strip()

    def validate(self) -> None:
        if not NAME_MIN_LENGTH <= len(self.name) <= NAME_MAX_LENGTH:
            raise ValidationError(
                f"O nome do evento deve ter entre {NAME_MIN_LENGTH} e {NAME_MAX_LENGTH} caracteres."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "event_date": self.event_date.isoformat(),
            "is_open": self.is_open,
        }

    @classmethod
    def from_dict(cls, row: dict[str, Any]) -> "Event":
        bruto = row.get("event_date")
        return cls(
            id=row.get("id"),
            name=row.get("name", ""),
            event_date=date.fromisoformat(bruto) if isinstance(bruto, str) else bruto,
            is_open=bool(row.get("is_open", False)),
            last_order_number=int(row.get("last_order_number") or 0),
            created_at=row.get("created_at"),
        )
