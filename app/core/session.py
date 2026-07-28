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


# ---------------------------------------------------------------------------
# Carrinho do cliente.
# As quantidades ficam nos proprios campos da tela (chave "qtd_<id>"), entao nao
# existe um segundo estado para manter sincronizado. O carrinho e apenas a
# leitura desses campos.
# ---------------------------------------------------------------------------
_QUANTITY_PREFIX = "qtd_"
_LAST_ORDER_KEY = "last_order"


def quantity_key(product_id: str) -> str:
    return f"{_QUANTITY_PREFIX}{product_id}"


def get_cart(product_ids: list[str]) -> dict[str, int]:
    """Mapa de id do produto para quantidade, considerando apenas o que foi escolhido."""
    carrinho = {}
    for product_id in product_ids:
        quantidade = int(st.session_state.get(quantity_key(product_id), 0) or 0)
        if quantidade > 0:
            carrinho[product_id] = quantidade
    return carrinho


def clear_cart(product_ids: list[str]) -> None:
    for product_id in product_ids:
        st.session_state.pop(quantity_key(product_id), None)


def set_last_order(order) -> None:
    """Guarda o resumo para exibir depois do envio."""
    st.session_state[_LAST_ORDER_KEY] = order


def get_last_order():
    """Le sem remover: o resumo precisa sobreviver a recargas da pagina."""
    return st.session_state.get(_LAST_ORDER_KEY)


def clear_last_order() -> None:
    st.session_state.pop(_LAST_ORDER_KEY, None)
