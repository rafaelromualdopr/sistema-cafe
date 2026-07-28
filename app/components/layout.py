"""Elementos visuais reutilizaveis por todas as areas."""
from __future__ import annotations

import streamlit as st

APP_TITLE = "Cafe da Igreja"


def setup_page() -> None:
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=":material/local_cafe:",
        layout="wide",
        initial_sidebar_state="collapsed",
    )


def page_header(title: str, subtitle: str | None = None) -> None:
    st.title(title)
    if subtitle:
        st.caption(subtitle)


def show_error(exc: Exception) -> None:
    """Mostra a mensagem da excecao da aplicacao ao usuario final."""
    st.error(str(exc), icon=":material/error:")


_FLASH_KEY = "_flash_message"


def set_flash(message: str) -> None:
    """Guarda uma mensagem de sucesso para exibir apos o st.rerun()."""
    st.session_state[_FLASH_KEY] = message


def render_flash() -> None:
    message = st.session_state.pop(_FLASH_KEY, None)
    if message:
        st.success(message, icon=":material/check_circle:")
