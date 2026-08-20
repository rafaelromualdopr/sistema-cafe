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


def _client_pages(is_default: bool) -> list[st.Page]:
    """Telas abertas ao participante. A de presenca e acessada pelo QR Code da
    entrada do mutirao, mas fica na navegacao para quem perder o link."""
    return [
        st.Page(
            f"{PAGES_DIR}/client_menu.py",
            title="Cardapio",
            icon=":material/local_cafe:",
            default=is_default,
        ),
        st.Page(
            f"{PAGES_DIR}/attendance.py",
            title="Presenca",
            icon=":material/how_to_reg:",
            url_path="presenca",
        ),
    ]


def _production_pages() -> list[st.Page]:
    """A fila e a primeira tela de quem esta logado: e onde a Equipe passa o evento."""
    return [
        st.Page(
            f"{PAGES_DIR}/production_queue.py",
            title="Fila de pedidos",
            icon=":material/receipt_long:",
            default=True,
        ),
        st.Page(
            f"{PAGES_DIR}/production_payments.py",
            title="Pagamentos",
            icon=":material/paid:",
        ),
    ]


def _admin_pages() -> list[st.Page]:
    return [
        st.Page(f"{PAGES_DIR}/admin_events.py", title="Evento", icon=":material/event:"),
        st.Page(f"{PAGES_DIR}/admin_products.py", title="Produtos", icon=":material/coffee:"),
        st.Page(
            f"{PAGES_DIR}/admin_attendance.py",
            title="Presencas",
            icon=":material/how_to_reg:",
        ),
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
        paginas = {
            "Producao": _production_pages(),
            "Cliente": _client_pages(is_default=False),
            "Administracao": _admin_pages(),
        }
    else:
        paginas = {"Cliente": _client_pages(is_default=True), "Equipe": [_login_page()]}

    st.navigation(paginas).run()


try:
    main()
except AppError as exc:
    show_error(exc)
