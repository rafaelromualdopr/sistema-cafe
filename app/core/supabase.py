"""Acesso ao cliente Supabase.

O cliente e mantido por sessao do navegador (st.session_state) e nao por processo.
Motivo: o Streamlit atende varios usuarios no mesmo processo e o cliente Supabase
guarda o estado de login internamente. Um cliente unico compartilhado faria o login
de um membro da Equipe vazar para os demais navegadores. O objeto e leve (HTTP),
entao o custo por sessao e irrelevante.
"""
from __future__ import annotations

from functools import lru_cache

from supabase import Client, create_client

from app.config.settings import get_settings
from app.core.exceptions import RepositoryError

_SESSION_KEY = "_supabase_client"


def _create_client() -> Client:
    settings = get_settings()
    try:
        return create_client(settings.supabase_url, settings.supabase_key)
    except Exception as exc:  # noqa: BLE001
        raise RepositoryError("Nao foi possivel conectar ao banco de dados.") from exc


@lru_cache(maxsize=1)
def _process_client() -> Client:
    """Fallback usado fora do runtime do Streamlit (testes, scripts)."""
    return _create_client()


def get_client() -> Client:
    try:
        import streamlit as st

        state = st.session_state
    except Exception:  # noqa: BLE001 - sem contexto de sessao
        return _process_client()

    if _SESSION_KEY not in state:
        state[_SESSION_KEY] = _create_client()
    return state[_SESSION_KEY]


def reset_client() -> None:
    """Descarta o cliente da sessao. Usado no logout para limpar o token."""
    try:
        import streamlit as st

        st.session_state.pop(_SESSION_KEY, None)
    except Exception:  # noqa: BLE001
        _process_client.cache_clear()
