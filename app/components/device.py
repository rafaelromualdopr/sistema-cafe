"""Identificacao do aparelho e leitura do GPS na pagina publica.

O navegador do participante e a unica fonte desses dois dados, entao os dois
saem daqui via streamlit-js-eval. Nenhuma regra de negocio: quem decide o que
fazer com a ausencia de GPS e o AttendanceService.
"""
from __future__ import annotations

import streamlit as st
from streamlit_js_eval import get_geolocation, streamlit_js_eval

from app.models.attendance import Location

_DEVICE_KEY = "device_id"
_STORAGE_KEY = "mutirao_device_id"

# Gera um identificador aleatorio na primeira visita e o reaproveita depois.
# Nao identifica a pessoa: serve para reencontrar a sessao aberta do aparelho e
# para sinalizar, no painel, um celular usado por gente demais.
_DEVICE_ID_JS = (
    "(function(){"
    f"var k='{_STORAGE_KEY}';"
    "var v=window.localStorage.getItem(k);"
    "if(!v){v=(window.crypto&&window.crypto.randomUUID)"
    "?window.crypto.randomUUID()"
    ":String(Date.now())+Math.random().toString(16).slice(2);"
    "window.localStorage.setItem(k,v);}"
    "return v;})()"
)


def get_device_id() -> str | None:
    """Identificador estavel do navegador. None enquanto o JS nao respondeu."""
    if st.session_state.get(_DEVICE_KEY):
        return st.session_state[_DEVICE_KEY]

    valor = streamlit_js_eval(js_expressions=_DEVICE_ID_JS, key="ler_device_id")
    if valor:
        st.session_state[_DEVICE_KEY] = str(valor)
    return st.session_state.get(_DEVICE_KEY)


def get_location() -> Location | None:
    """Posicao atual do aparelho. None se o participante negou ou ainda nao respondeu."""
    leitura = get_geolocation()
    coordenadas = (leitura or {}).get("coords") or {}
    latitude = coordenadas.get("latitude")
    longitude = coordenadas.get("longitude")
    if latitude is None or longitude is None:
        return None
    return Location(
        lat=float(latitude),
        lng=float(longitude),
        accuracy_m=_optional_float(coordenadas.get("accuracy")),
    )


def _optional_float(value) -> float | None:
    return None if value is None else float(value)
