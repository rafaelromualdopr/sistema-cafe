"""Configuracao da aplicacao, carregada uma unica vez por processo."""
from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv

from app.core.exceptions import ConfigError


@dataclass(frozen=True)
class Settings:
    supabase_url: str
    supabase_key: str
    environment: str = "dev"

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "prod"


def _read(key: str) -> str:
    """Le a variavel do st.secrets (deploy) com fallback para o ambiente (.env local)."""
    try:
        import streamlit as st

        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:  # noqa: BLE001 - fora do runtime do Streamlit ou sem secrets.toml
        pass
    return os.getenv(key, "").strip()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    load_dotenv()

    url = _read("SUPABASE_URL")
    # SUPABASE_KEY e o nome atual (chave publishable). SUPABASE_ANON_KEY e aceito
    # para compatibilidade com as chaves legadas, que a Supabase remove no fim de 2026.
    key = _read("SUPABASE_KEY") or _read("SUPABASE_ANON_KEY")

    missing = [name for name, value in (("SUPABASE_URL", url), ("SUPABASE_KEY", key)) if not value]
    if missing:
        raise ConfigError(
            "Configuracao ausente: " + ", ".join(missing) + ". Preencha o arquivo .env (veja .env.example)."
        )

    return Settings(
        supabase_url=_normalize_url(url),
        supabase_key=key,
        environment=_read("APP_ENVIRONMENT") or "dev",
    )


def _normalize_url(url: str) -> str:
    """Aceita a URL colada do painel, com ou sem o sufixo /rest/v1 e a barra final."""
    url = url.rstrip("/")
    for sufixo in ("/rest/v1", "/auth/v1"):
        if url.endswith(sufixo):
            url = url[: -len(sufixo)]
    return url.rstrip("/")
