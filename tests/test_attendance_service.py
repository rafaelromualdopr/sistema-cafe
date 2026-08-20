"""Regras do controle de presenca, sem tocar no banco."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from app.core.exceptions import ValidationError
from app.models.attendance import Attendance, Location
from app.models.enums import AttendanceStatus
from app.services.attendance_service import AttendanceService

AGORA = datetime(2026, 8, 22, 18, 0, tzinfo=timezone.utc)
NO_LOCAL = Location(lat=-19.9163, lng=-43.9218, accuracy_m=15.0)


class FakeAttendanceRepository:
    def __init__(self, attendances: list[Attendance] | None = None) -> None:
        self.attendances = attendances or []
        self.ultimo_payload: dict | None = None

    def get_open_by_device(self, device_id: str) -> Attendance | None:
        return next(
            (a for a in self.attendances if a.device_id == device_id and a.is_open), None
        )

    def check_in(self, payload: dict) -> Attendance:
        self.ultimo_payload = payload
        presenca = Attendance(
            id=f"pr-{len(self.attendances) + 1}",
            name=payload["p_name"],
            team=payload["p_team"],
            device_id=payload["p_device_id"],
            checkin_at=AGORA,
            checkin_distance_m=payload["p_distance_m"],
        )
        self.attendances.append(presenca)
        return presenca

    def check_out(self, payload: dict) -> Attendance:
        self.ultimo_payload = payload
        presenca = self.get_open_by_device(payload["p_device_id"])
        assert presenca is not None
        presenca.checkout_at = AGORA + timedelta(minutes=90)
        return presenca

    def list_all(self) -> list[Attendance]:
        return self.attendances

    def set_status(self, attendance_id: str, status: AttendanceStatus) -> Attendance:
        presenca = next(a for a in self.attendances if a.id == attendance_id)
        presenca.status = status
        return presenca


def build_service(attendances: list[Attendance] | None = None) -> AttendanceService:
    return AttendanceService(repository=FakeAttendanceRepository(attendances))  # type: ignore[arg-type]


def presenca(minutos: int | None, status: AttendanceStatus, team: str = "Cozinha") -> Attendance:
    return Attendance(
        id="pr-x",
        name="Maria",
        team=team,
        device_id="dev-1",
        checkin_at=AGORA,
        checkout_at=None if minutos is None else AGORA + timedelta(minutes=minutos),
        status=status,
    )


# -- Ponto -------------------------------------------------------------------


def test_ponto_exige_aprovacao_saida_e_uma_hora():
    assert presenca(90, AttendanceStatus.APROVADO).point == 1
    assert presenca(60, AttendanceStatus.APROVADO).point == 1
    assert presenca(59, AttendanceStatus.APROVADO).point == 0
    assert presenca(None, AttendanceStatus.APROVADO).point == 0
    assert presenca(90, AttendanceStatus.PENDENTE).point == 0
    assert presenca(90, AttendanceStatus.REPROVADO).point == 0


# -- Check-in / check-out ----------------------------------------------------


def test_check_in_grava_distancia_do_local():
    service = build_service()
    criada = service.check_in("Maria Silva", "Cozinha", "dev-1", NO_LOCAL)
    assert criada.checkin_distance_m is not None
    assert criada.checkin_distance_m < 50


def test_check_in_sem_localizacao_e_recusado():
    service = build_service()
    with pytest.raises(ValidationError, match="localizacao"):
        service.check_in("Maria Silva", "Cozinha", "dev-1", None)


def test_check_in_recusa_equipe_fora_da_lista():
    service = build_service()
    with pytest.raises(ValidationError, match="equipe"):
        service.check_in("Maria Silva", "Equipe X", "dev-1", NO_LOCAL)


def test_check_in_recusa_nome_curto():
    service = build_service()
    with pytest.raises(ValidationError):
        service.check_in("M", "Cozinha", "dev-1", NO_LOCAL)


def test_check_in_recusa_aparelho_sem_identificacao():
    service = build_service()
    with pytest.raises(ValidationError, match="aparelho"):
        service.check_in("Maria Silva", "Cozinha", "", NO_LOCAL)


def test_check_out_encerra_a_sessao_aberta():
    service = build_service()
    service.check_in("Maria Silva", "Cozinha", "dev-1", NO_LOCAL)
    encerrada = service.check_out("dev-1", NO_LOCAL)
    assert encerrada.minutes == 90
    assert service.get_open_session("dev-1") is None


# -- Apoio a conferencia -----------------------------------------------------


def test_sinaliza_aparelho_com_tres_nomes():
    presencas = [
        Attendance(name=nome, team="Cozinha", device_id="dev-1")
        for nome in ("Ana", "Bruno", "Carla")
    ]
    presencas.append(Attendance(name="Davi", team="Ordem", device_id="dev-2"))
    suspeitos = AttendanceService.suspicious_devices(presencas)
    assert set(suspeitos) == {"dev-1"}


def test_totais_por_equipe_contam_apenas_presencas_com_ponto():
    presencas = [
        presenca(90, AttendanceStatus.APROVADO, "Cozinha"),
        presenca(120, AttendanceStatus.APROVADO, "Cozinha"),
        presenca(120, AttendanceStatus.PENDENTE, "Cozinha"),
        presenca(30, AttendanceStatus.APROVADO, "Ordem"),
    ]
    assert AttendanceService.totals_by_team(presencas)["Cozinha"] == (2, 210)
    assert AttendanceService.totals_by_team(presencas)["Ordem"] == (0, 0)


def test_csv_tem_cabecalho_e_uma_linha_por_presenca():
    linhas = AttendanceService.to_csv(
        [presenca(90, AttendanceStatus.APROVADO)]
    ).strip().splitlines()
    assert linhas[0].startswith("nome;equipe;entrada")
    assert len(linhas) == 2
    assert linhas[1].endswith(";aprovado;1")
