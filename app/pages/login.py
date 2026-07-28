"""Acesso da Equipe e da Administracao. O cliente nao faz login."""
from __future__ import annotations

import streamlit as st

from app.components.layout import page_header, show_error
from app.core.exceptions import AppError
from app.core.session import set_current_user
from app.services.auth_service import AuthService

_, coluna_central, _ = st.columns([1, 2, 1])

with coluna_central:
    page_header("Acesso da Equipe", "Somente Equipe e Administracao precisam entrar.")

    with st.form("login_form"):
        email = st.text_input("E-mail")
        senha = st.text_input("Senha", type="password")
        entrar = st.form_submit_button("Entrar", type="primary", use_container_width=True)

    if entrar:
        try:
            set_current_user(AuthService().sign_in(email, senha))
        except AppError as exc:
            show_error(exc)
        else:
            st.rerun()
