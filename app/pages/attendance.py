"""Area publica do mutirao: check-in e check-out pelo QR Code da entrada.

Uma tela so, com um botao visivel de cada vez. Quem chega esta em pe, com o
celular na mao e a fila andando: qualquer escolha a mais e tempo perdido.
"""
from __future__ import annotations

import streamlit as st

from app.components.device import get_device_id, get_location
from app.components.layout import page_header, render_flash, set_flash, show_error
from app.core.exceptions import AppError
from app.models.attendance import MIN_DURATION_MINUTES
from app.services.attendance_service import AttendanceService
from app.utils.constants import ATTENDANCE_TEAMS
from app.utils.formatters import format_duration, format_time

service = AttendanceService()

page_header(
    "Presenca - Mutirao de Pizza",
    "Registre a entrada ao chegar e a saida ao ir embora.",
)
render_flash()

device_id = get_device_id()
if not device_id:
    st.info("Preparando o registro. Aguarde um instante.")
    st.stop()

localizacao = get_location()
if localizacao is None:
    st.warning(
        "Permita o acesso a localizacao no navegador. Sem isso a presenca nao "
        "pode ser registrada.",
        icon=":material/location_on:",
    )

try:
    sessao_aberta = service.get_open_session(device_id)
except AppError as exc:
    show_error(exc)
    st.stop()

# ---------------------------------------------------------------------------
# Ja fez check-in: a unica acao possivel e sair.
# ---------------------------------------------------------------------------
if sessao_aberta is not None:
    with st.container(border=True):
        st.subheader(sessao_aberta.name)
        st.caption(f"{sessao_aberta.team} - entrada as {format_time(sessao_aberta.checkin_at)}")

    st.info(
        f"Permaneca pelo menos {MIN_DURATION_MINUTES} minutos e registre a saida "
        "antes de ir embora. Sem saida registrada, a presenca nao pontua."
    )

    if st.button(
        "Registrar saida",
        type="primary",
        use_container_width=True,
        disabled=localizacao is None,
    ):
        try:
            encerrada = service.check_out(device_id, localizacao)
        except AppError as exc:
            show_error(exc)
        else:
            set_flash(
                f"Saida registrada. Voce ficou {format_duration(encerrada.minutes)}. "
                "Obrigado!"
            )
            st.rerun()
    st.stop()

# ---------------------------------------------------------------------------
# Primeira vez no aparelho (ou ja saiu): registrar entrada.
# ---------------------------------------------------------------------------
with st.form("registrar_entrada"):
    nome = st.text_input("Seu nome completo")
    equipe = st.selectbox("Equipe", ATTENDANCE_TEAMS, index=None, placeholder="Selecione")
    entrar = st.form_submit_button(
        "Registrar entrada",
        type="primary",
        use_container_width=True,
        disabled=localizacao is None,
    )

if entrar:
    try:
        service.check_in(nome, equipe or "", device_id, localizacao)
    except AppError as exc:
        show_error(exc)
    else:
        set_flash("Entrada registrada. Bom mutirao!")
        st.rerun()
