"""Administracao > Presencas: conferir, aprovar e exportar o mutirao.

A validacao manual e a unica trava real contra registro indevido: IP nao serve
(o Wi-Fi da igreja e o 4G compartilham o mesmo endereco) e o GPS de celular em
ambiente fechado erra dezenas de metros. Distancia e aparelho aparecem aqui
como apoio a conferencia, nunca como bloqueio automatico.
"""
from __future__ import annotations

from datetime import datetime, timezone

import streamlit as st

from app.components.layout import page_header, render_flash, set_flash, show_error
from app.core.exceptions import AppError
from app.models.enums import AttendanceStatus
from app.services.attendance_service import AttendanceService
from app.utils.constants import ATTENDANCE_TEAMS
from app.utils.formatters import format_duration, format_local_datetime, format_time

service = AttendanceService()

page_header("Presencas", "Mutirao de Pizza IX EJC Paraiso.")
render_flash()

try:
    presencas = service.list_all()
except AppError as exc:
    show_error(exc)
    st.stop()

if not presencas:
    st.info("Nenhuma presenca registrada ainda.")
    st.stop()

aparelhos_suspeitos = service.suspicious_devices(presencas)
if aparelhos_suspeitos:
    st.warning(
        f"{len(aparelhos_suspeitos)} aparelho(s) com 3 ou mais nomes diferentes. "
        "Confira antes de aprovar.",
        icon=":material/warning:",
    )

# ---------------------------------------------------------------------------
# Filtros
# ---------------------------------------------------------------------------
coluna_situacao, coluna_equipe, coluna_busca = st.columns([1, 1, 2])
situacoes = coluna_situacao.multiselect(
    "Situacao",
    list(AttendanceStatus),
    default=[AttendanceStatus.PENDENTE],
    format_func=lambda status: status.label,
)
equipes = coluna_equipe.multiselect("Equipe", ATTENDANCE_TEAMS)
busca = coluna_busca.text_input("Buscar por nome", placeholder="Parte do nome")

filtradas = [
    presenca
    for presenca in presencas
    if (not situacoes or presenca.status in situacoes)
    and (not equipes or presenca.team in equipes)
    and (not busca or busca.strip().casefold() in presenca.name.casefold())
]

st.caption(f"{len(filtradas)} de {len(presencas)} registro(s).")

# ---------------------------------------------------------------------------
# Lista
# ---------------------------------------------------------------------------
agora = datetime.now(timezone.utc)

for presenca in filtradas:
    with st.container(border=True):
        coluna_dados, coluna_acoes = st.columns([3, 1], vertical_alignment="center")

        duracao = "em andamento" if presenca.is_open else format_duration(presenca.minutes)
        coluna_dados.write(f"**{presenca.name}** - {presenca.team}")
        coluna_dados.caption(
            f"{format_local_datetime(presenca.checkin_at)} ate "
            f"{format_time(presenca.checkout_at) if presenca.checkout_at else '-'} "
            f"({duracao}) - {presenca.status.label} - "
            f"{'vale ponto' if presenca.point else 'sem ponto'}"
        )

        detalhes = []
        if presenca.checkin_distance_m is not None:
            detalhes.append(f"entrada a {presenca.checkin_distance_m:.0f} m do local")
        if presenca.checkout_distance_m is not None:
            detalhes.append(f"saida a {presenca.checkout_distance_m:.0f} m")
        if presenca.device_id in aparelhos_suspeitos:
            nomes = len(aparelhos_suspeitos[presenca.device_id])
            detalhes.append(f"aparelho com {nomes} nomes")
        if detalhes:
            coluna_dados.caption(" - ".join(detalhes))

        if presenca.status is not AttendanceStatus.APROVADO:
            if coluna_acoes.button(
                "Aprovar", key=f"aprovar_{presenca.id}", use_container_width=True
            ):
                try:
                    service.approve(presenca.id)
                except AppError as exc:
                    show_error(exc)
                else:
                    set_flash(f"Presenca de {presenca.name} aprovada.")
                    st.rerun()

        if presenca.status is not AttendanceStatus.REPROVADO:
            if coluna_acoes.button(
                "Reprovar", key=f"reprovar_{presenca.id}", use_container_width=True
            ):
                try:
                    service.reject(presenca.id)
                except AppError as exc:
                    show_error(exc)
                else:
                    set_flash(f"Presenca de {presenca.name} reprovada.")
                    st.rerun()

# ---------------------------------------------------------------------------
# Conferencia e exportacao
# ---------------------------------------------------------------------------
st.divider()

totais = service.totals_by_team(presencas)
if totais:
    st.subheader("Parcial por equipe")
    st.caption("Apenas conferencia. A apuracao oficial e feita na planilha.")
    st.dataframe(
        [
            {"Equipe": equipe, "Pontos": pontos, "Horas": round(minutos / 60, 2)}
            for equipe, (pontos, minutos) in totais.items()
        ],
        hide_index=True,
        use_container_width=True,
    )

st.download_button(
    "Exportar CSV",
    data=service.to_csv(presencas).encode("utf-8-sig"),
    file_name=f"presencas_mutirao_{agora.strftime('%Y%m%d_%H%M')}.csv",
    mime="text/csv",
    use_container_width=True,
)
