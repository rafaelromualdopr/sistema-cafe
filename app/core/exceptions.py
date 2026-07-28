"""Excecoes da aplicacao. Mensagens sao exibidas ao usuario final, entao devem ser claras."""
from __future__ import annotations


class AppError(Exception):
    """Erro base da aplicacao."""


class ConfigError(AppError):
    """Configuracao ausente ou invalida."""


class ValidationError(AppError):
    """Dado invalido informado pelo usuario ou regra de negocio violada."""


class NotFoundError(AppError):
    """Registro nao encontrado."""


class RepositoryError(AppError):
    """Falha na comunicacao com o banco de dados."""


class AuthError(AppError):
    """Falha de autenticacao ou acesso negado."""
