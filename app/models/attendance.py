"""Entidade Presenca: um par entrada/saida de um participante no mutirao.

Idas e vindas geram varias linhas. A soma por equipe e feita na planilha, fora
do sistema. Minutos e ponto sao calculados, nunca gravados: se a regra mudar,
nao existe coluna desatualizada no banco.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Final

from app.core.exceptions import ValidationError
from app.models.enums import AttendanceStatus
from app.utils.constants import ATTENDANCE_TEAMS
from app.utils.formatters import parse_timestamp

NAME_MIN_LENGTH: Final[int] = 2
NAME_MAX_LENGTH: Final[int] = 60

# Tempo minimo de permanencia para a presenca valer ponto.
MIN_DURATION_MINUTES: Final[int] = 60


@dataclass(frozen=True)
class Location:
    """Leitura do GPS do aparelho no momento do registro."""

    lat: float
    lng: float
    accuracy_m: float | None = None


@dataclass
class Attendance:
    name: str = ""
    team: str = ""
    device_id: str = ""
    id: str | None = None

    checkin_at: datetime | None = None
    checkout_at: datetime | None = None

    checkin_lat: float | None = None
    checkin_lng: float | None = None
    checkin_accuracy_m: float | None = None
    checkin_distance_m: float | None = None

    checkout_lat: float | None = None
    checkout_lng: float | None = None
    checkout_accuracy_m: float | None = None
    checkout_distance_m: float | None = None

    status: AttendanceStatus = AttendanceStatus.PENDENTE

    def __post_init__(self) -> None:
        self.name = (self.name or "").strip()
        self.team = (self.team or "").strip()

    def validate(self) -> None:
        if not NAME_MIN_LENGTH <= len(self.name) <= NAME_MAX_LENGTH:
            raise ValidationError(
                f"O nome deve ter entre {NAME_MIN_LENGTH} e {NAME_MAX_LENGTH} caracteres."
            )
        if self.team not in ATTENDANCE_TEAMS:
            raise ValidationError("Selecione a sua equipe.")

    @property
    def is_open(self) -> bool:
        """Entrou e ainda nao saiu."""
        return self.checkout_at is None

    @property
    def minutes(self) -> int | None:
        """Duracao da permanencia. None enquanto nao houver check-out."""
        if self.checkin_at is None or self.checkout_at is None:
            return None
        return int((self.checkout_at - self.checkin_at).total_seconds() // 60)

    @property
    def point(self) -> int:
        """1 se a presenca vale ponto para a equipe, senao 0.

        Sem check-out nao pontua: nao existe encerramento automatico de sessao.
        """
        minutos = self.minutes
        valida = (
            self.status is AttendanceStatus.APROVADO
            and minutos is not None
            and minutos >= MIN_DURATION_MINUTES
        )
        return 1 if valida else 0

    @classmethod
    def from_dict(cls, row: dict[str, Any]) -> "Attendance":
        return cls(
            id=row.get("id"),
            name=row.get("name", ""),
            team=row.get("team", ""),
            device_id=row.get("device_id", ""),
            checkin_at=parse_timestamp(row.get("checkin_at")),
            checkout_at=parse_timestamp(row.get("checkout_at")),
            checkin_lat=_to_float(row.get("checkin_lat")),
            checkin_lng=_to_float(row.get("checkin_lng")),
            checkin_accuracy_m=_to_float(row.get("checkin_accuracy_m")),
            checkin_distance_m=_to_float(row.get("checkin_distance_m")),
            checkout_lat=_to_float(row.get("checkout_lat")),
            checkout_lng=_to_float(row.get("checkout_lng")),
            checkout_accuracy_m=_to_float(row.get("checkout_accuracy_m")),
            checkout_distance_m=_to_float(row.get("checkout_distance_m")),
            status=AttendanceStatus(row.get("status", AttendanceStatus.PENDENTE.value)),
        )


def _to_float(value: Any) -> float | None:
    if value is None or value == "":
        return None
    return float(value)
