"""Acesso a tabela attendances.

O participante e anonimo e nao recebe permissao direta na tabela: check-in,
check-out e a consulta da sessao aberta passam por funcoes security definer,
pelo mesmo motivo de create_order - uma policy de select para anon exporia a
lista de presencas de todo mundo.
"""
from __future__ import annotations

from typing import Any

from app.core.exceptions import RepositoryError
from app.core.supabase import get_client
from app.models.attendance import Attendance
from app.models.enums import AttendanceStatus
from app.repositories.base_repository import BaseRepository


class AttendanceRepository(BaseRepository[Attendance]):
    table_name = "attendances"

    def _to_model(self, row: dict[str, Any]) -> Attendance:
        return Attendance.from_dict(row)

    # -- Participante (anonimo, via RPC) -------------------------------------

    def get_open_by_device(self, device_id: str) -> Attendance | None:
        """Sessao sem check-out do aparelho. No maximo uma por vez."""
        rows = self._run(
            lambda: get_client().rpc(
                "attendance_open_session", {"p_device_id": device_id}
            ).execute(),
            "Nao foi possivel verificar se voce ja fez check-in.",
        )
        return self._first([row for row in rows if row])

    def check_in(self, payload: dict[str, Any]) -> Attendance:
        rows = self._run(
            lambda: get_client().rpc("attendance_check_in", payload).execute(),
            "Nao foi possivel registrar a sua entrada.",
        )
        criado = self._first(rows)
        if criado is None:
            raise RepositoryError("A entrada nao foi registrada.")
        return criado

    def check_out(self, payload: dict[str, Any]) -> Attendance:
        rows = self._run(
            lambda: get_client().rpc("attendance_check_out", payload).execute(),
            "Nao foi possivel registrar a sua saida.",
        )
        atualizado = self._first(rows)
        if atualizado is None:
            raise RepositoryError("A saida nao foi registrada.")
        return atualizado

    # -- Coordenacao (autenticada, acesso direto a tabela) -------------------

    def list_all(self) -> list[Attendance]:
        rows = self._run(
            lambda: self._table().select("*").order("checkin_at", desc=True).execute(),
            "Nao foi possivel carregar as presencas.",
        )
        return self._models(rows)

    def set_status(self, attendance_id: str, status: AttendanceStatus) -> Attendance:
        rows = self._run(
            lambda: self._table()
            .update({"status": status.value})
            .eq("id", attendance_id)
            .execute(),
            "Nao foi possivel alterar a situacao da presenca.",
        )
        atualizado = self._first(rows)
        if atualizado is None:
            raise RepositoryError("A presenca nao foi atualizada.")
        return atualizado
