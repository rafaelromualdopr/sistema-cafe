"""Ponto de entrada. Monta a navegacao conforme a area do usuario."""
from __future__ import annotations

import streamlit as st

from app.components.layout import setup_page, show_error
from app.core.exceptions import AppError
from app.core.session import clear_session, get_current_user, is_authenticated
from app.services.auth_service import AuthService

PAGES_DIR = "app/pages"


def _staff_pages() -> dict[str, list[st.Page]]:
    # Area do Cliente entra aqui como paginas publicas na proxima etapa (Pedidos).
    return {
        "Administracao": [
            st.Page(f"{PAGES_DIR}/admin_products.py", title="Produtos", icon=":material/coffee:")
        ]
    }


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

    if not is_authenticated():
        st.navigation(
            [st.Page(f"{PAGES_DIR}/login.py", title="Entrar", icon=":material/login:")]
        ).run()
        return

    _render_sidebar()
    st.navigation(_staff_pages()).run()


try:
    main()
except AppError as exc:
    show_error(exc)
