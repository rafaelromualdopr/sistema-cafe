"""Ponto de entrada. Monta a navegacao conforme a area do usuario.

O Cardapio e publico: o participante nao faz login. Administracao e Producao
ficam atras de autenticacao.
"""
from __future__ import annotations

import streamlit as st

from app.components.layout import setup_page, show_error
from app.core.exceptions import AppError
from app.core.session import clear_session, get_current_user, is_authenticated
from app.services.auth_service import AuthService

PAGES_DIR = "app/pages"


def _client_pages() -> list[st.Page]:
    return [
        st.Page(
            f"{PAGES_DIR}/client_menu.py",
            title="Cardapio",
            icon=":material/local_cafe:",
            default=True,
        )
    ]


def _admin_pages() -> list[st.Page]:
    return [
        st.Page(f"{PAGES_DIR}/admin_events.py", title="Evento", icon=":material/event:"),
        st.Page(f"{PAGES_DIR}/admin_products.py", title="Produtos", icon=":material/coffee:"),
    ]


def _login_page() -> st.Page:
    return st.Page(f"{PAGES_DIR}/login.py", title="Entrar", icon=":material/login:")


def _render_sidebar() -> None:
    usuario = get_current_user()
    if usuario is None:
        return
    with st.sidebar:
        st.caption(usuario.email)
        if st.button("Sair", use_container_width=True):
            AuthService().sign_out()
            clear_session()
            st.rerun()


def main() -> None:
    setup_page()

    if is_authenticated():
        _render_sidebar()
        paginas = {"Cliente": _client_pages(), "Administracao": _admin_pages()}
    else:
        paginas = {"Cliente": _client_pages(), "Equipe": [_login_page()]}

    st.navigation(paginas).run()


try:
    main()
except AppError as exc:
    show_error(exc)
