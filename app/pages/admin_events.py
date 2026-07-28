"""Administracao > Evento: abre e fecha o evento que recebe pedidos."""
from __future__ import annotations

from datetime import date

import streamlit as st

from app.components.layout import page_header, render_flash, set_flash, show_error
from app.core.exceptions import AppError
from app.services.event_service import EventService

service = EventService()

page_header("Evento", "Sem evento aberto, os participantes nao conseguem pedir.")
render_flash()

try:
    aberto = service.get_open()
    eventos = service.list_all()
except AppError as exc:
    show_error(exc)
    st.stop()

if aberto is not None:
    with st.container(border=True):
        st.subheader(f"{aberto.name} - aberto")
        st.caption(
            f"{aberto.event_date.strftime('%d/%m/%Y')} - "
            f"{aberto.last_order_number} pedido(s) recebido(s)"
        )
        if st.button("Fechar evento", type="primary", use_container_width=True):
            try:
                service.close(aberto.id)
            except AppError as exc:
                show_error(exc)
            else:
                set_flash(f"Evento '{aberto.name}' fechado.")
                st.rerun()
else:
    st.warning("Nenhum evento aberto. Os participantes nao conseguem fazer pedidos.")

    with st.form("abrir_evento", clear_on_submit=True):
        nome = st.text_input("Nome do evento", placeholder="Culto de domingo")
        data = st.date_input("Data", value=date.today(), format="DD/MM/YYYY")
        if st.form_submit_button("Abrir evento", type="primary", use_container_width=True):
            try:
                service.open_new(nome, data)
            except AppError as exc:
                show_error(exc)
            else:
                set_flash(f"Evento '{nome}' aberto.")
                st.rerun()

encerrados = [evento for evento in eventos if not evento.is_open]
if encerrados:
    st.subheader("Eventos encerrados")
    for evento in encerrados:
        coluna_nome, coluna_acao = st.columns([4, 1])
        coluna_nome.write(
            f"{evento.name} - {evento.event_date.strftime('%d/%m/%Y')} - "
            f"{evento.last_order_number} pedido(s)"
        )
        if coluna_acao.button("Reabrir", key=f"reabrir_{evento.id}"):
            try:
                service.reopen(evento.id)
            except AppError as exc:
                show_error(exc)
            else:
                set_flash(f"Evento '{evento.name}' reaberto.")
                st.rerun()
