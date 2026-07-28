"""Estado da sessao do navegador. Unico ponto que conhece st.session_state."""
from __future__ import annotations

import streamlit as st

from app.services.auth_service import StaffUser

_USER_KEY = "staff_user"


def set_current_user(user: StaffUser) -> None:
    st.session_state[_USER_KEY] = user


def get_current_user() -> StaffUser | None:
    return st.session_state.get(_USER_KEY)


def is_authenticated() -> bool:
    return get_current_user() is not None


def clear_session() -> None:
    st.session_state.pop(_USER_KEY, None)
