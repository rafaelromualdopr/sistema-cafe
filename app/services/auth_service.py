"""Autenticacao de Equipe e Administracao via Supabase Auth."""
from __future__ import annotations

from dataclasses import dataclass

from app.core.exceptions import AuthError
from app.core.supabase import get_client, reset_client


@dataclass(frozen=True)
class StaffUser:
    id: str
    email: str


class AuthService:
    def sign_in(self, email: str, password: str) -> StaffUser:
        email = (email or "").strip().lower()
        if not email or not password:
            raise AuthError("Informe e-mail e senha.")

        try:
            response = get_client().auth.sign_in_with_password(
                {"email": email, "password": password}
            )
        except Exception as exc:  # noqa: BLE001 - a lib nao expoe um tipo estavel
            raise AuthError("E-mail ou senha invalidos.") from exc

        user = getattr(response, "user", None)
        if user is None:
            raise AuthError("E-mail ou senha invalidos.")
        return StaffUser(id=str(user.id), email=str(user.email))

    def sign_out(self) -> None:
        try:
            get_client().auth.sign_out()
        except Exception:  # noqa: BLE001 - logout nunca deve travar a interface
            pass
        finally:
            reset_client()
