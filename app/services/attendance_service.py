"""Regras de negocio do controle de presenca do mutirao."""
from __future__ import annotations

import csv
import io
from collections import Counter

from app.core.exceptions import ValidationError
from app.models.attendance import Attendance, Location
from app.models.enums import AttendanceStatus
from app.repositories.attendance_repository import AttendanceRepository
from app.utils.formatters import format_local_datetime
from app.utils.geo import distance_from_event

# A partir de quantos nomes diferentes no mesmo aparelho o painel sinaliza.
# Um celular emprestado para um colega e normal; tres nomes ja pede conferencia.
DEVICE_ALERT_THRESHOLD = 3

CSV_COLUMNS = (
    "nome",
    "equipe",
    "entrada",
    "saida",
    "minutos",
    "dist_entrada_m",
    "dist_saida_m",
    "situacao",
    "ponto",
)


class AttendanceService:
    def __init__(self, repository: AttendanceRepository | None = None) -> None:
        self._repository = repository or AttendanceRepository()

    # -- Participante --------------------------------------------------------

    def get_open_session(self, device_id: str) -> Attendance | None:
        """Presenca em aberto do aparelho, se existir."""
        self._ensure_device(device_id)
        return self._repository.get_open_by_device(device_id)

    def check_in(
        self, name: str, team: str, device_id: str, location: Location | None
    ) -> Attendance:
        self._ensure_device(device_id)
        presenca = Attendance(name=name, team=team, device_id=device_id)
        presenca.validate()
        localizacao = self._ensure_location(location)

        return self._repository.check_in(
            {
                "p_name": presenca.name,
                "p_team": presenca.team,
                "p_device_id": device_id,
                "p_lat": localizacao.lat,
                "p_lng": localizacao.lng,
                "p_accuracy_m": localizacao.accuracy_m,
                "p_distance_m": distance_from_event(localizacao.lat, localizacao.lng),
            }
        )

    def check_out(self, device_id: str, location: Location | None) -> Attendance:
        self._ensure_device(device_id)
        localizacao = self._ensure_location(location)

        return self._repository.check_out(
            {
                "p_device_id": device_id,
                "p_lat": localizacao.lat,
                "p_lng": localizacao.lng,
                "p_accuracy_m": localizacao.accuracy_m,
                "p_distance_m": distance_from_event(localizacao.lat, localizacao.lng),
            }
        )

    # -- Coordenacao ---------------------------------------------------------

    def list_all(self) -> list[Attendance]:
        return self._repository.list_all()

    def approve(self, attendance_id: str) -> Attendance:
        return self._repository.set_status(attendance_id, AttendanceStatus.APROVADO)

    def reject(self, attendance_id: str) -> Attendance:
        return self._repository.set_status(attendance_id, AttendanceStatus.REPROVADO)

    def reset_status(self, attendance_id: str) -> Attendance:
        return self._repository.set_status(attendance_id, AttendanceStatus.PENDENTE)

    @staticmethod
    def suspicious_devices(attendances: list[Attendance]) -> dict[str, set[str]]:
        """Aparelhos com nomes demais. Nao bloqueia nada: so orienta a conferencia."""
        nomes_por_aparelho: dict[str, set[str]] = {}
        for presenca in attendances:
            nomes_por_aparelho.setdefault(presenca.device_id, set()).add(
                presenca.name.casefold()
            )
        return {
            device_id: nomes
            for device_id, nomes in nomes_por_aparelho.items()
            if len(nomes) >= DEVICE_ALERT_THRESHOLD
        }

    @staticmethod
    def totals_by_team(attendances: list[Attendance]) -> dict[str, tuple[int, int]]:
        """Por equipe: (pontos, minutos). Conferencia rapida na tela; a apuracao
        oficial continua sendo feita na planilha a partir do CSV."""
        pontos: Counter[str] = Counter()
        minutos: Counter[str] = Counter()
        for presenca in attendances:
            pontos[presenca.team] += presenca.point
            if presenca.point:
                minutos[presenca.team] += presenca.minutes or 0
        return {equipe: (pontos[equipe], minutos[equipe]) for equipe in sorted(pontos)}

    @staticmethod
    def to_csv(attendances: list[Attendance]) -> str:
        """CSV para a planilha de apuracao. Uma linha por par entrada/saida."""
        buffer = io.StringIO()
        writer = csv.writer(buffer, delimiter=";")
        writer.writerow(CSV_COLUMNS)
        for presenca in attendances:
            writer.writerow(
                [
                    presenca.name,
                    presenca.team,
                    format_local_datetime(presenca.checkin_at),
                    format_local_datetime(presenca.checkout_at),
                    presenca.minutes if presenca.minutes is not None else "",
                    _round(presenca.checkin_distance_m),
                    _round(presenca.checkout_distance_m),
                    presenca.status.value,
                    presenca.point,
                ]
            )
        return buffer.getvalue()

    # -- Apoio ---------------------------------------------------------------

    @staticmethod
    def _ensure_device(device_id: str) -> None:
        if not device_id:
            raise ValidationError(
                "Nao foi possivel identificar o aparelho. Recarregue a pagina."
            )

    @staticmethod
    def _ensure_location(location: Location | None) -> Location:
        """GPS e obrigatorio: sem localizacao a presenca nao pode ser conferida."""
        if location is None:
            raise ValidationError(
                "Permita o acesso a localizacao no navegador para registrar a presenca."
            )
        return location


def _round(value: float | None) -> str:
    return "" if value is None else str(int(round(value)))
