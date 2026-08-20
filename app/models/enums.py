"""Situacoes do pedido. Producao e pagamento sao eixos independentes.

Os valores espelham os enums do Postgres criados em database/schema.sql.
"""
from __future__ import annotations

from enum import Enum


class OrderStatus(str, Enum):
    EM_ESPERA = "em_espera"
    EM_PRODUCAO = "em_producao"
    FINALIZADO = "finalizado"
    CANCELADO = "cancelado"

    @property
    def label(self) -> str:
        return _ORDER_STATUS_LABELS[self]

    @property
    def is_final(self) -> bool:
        return self in (OrderStatus.FINALIZADO, OrderStatus.CANCELADO)


class PaymentStatus(str, Enum):
    PENDENTE = "pendente"
    PAGO = "pago"

    @property
    def label(self) -> str:
        return "Pago" if self is PaymentStatus.PAGO else "Pendente"


_ORDER_STATUS_LABELS: dict[OrderStatus, str] = {
    OrderStatus.EM_ESPERA: "Em espera",
    OrderStatus.EM_PRODUCAO: "Em producao",
    OrderStatus.FINALIZADO: "Finalizado",
    OrderStatus.CANCELADO: "Cancelado",
}

# Avanco normal na cozinha.
NEXT_STATUS: dict[OrderStatus, OrderStatus] = {
    OrderStatus.EM_ESPERA: OrderStatus.EM_PRODUCAO,
    OrderStatus.EM_PRODUCAO: OrderStatus.FINALIZADO,
}

# Desfazer um toque errado, que acontece com o celular na mao e fila andando.
PREVIOUS_STATUS: dict[OrderStatus, OrderStatus] = {
    OrderStatus.EM_PRODUCAO: OrderStatus.EM_ESPERA,
    OrderStatus.FINALIZADO: OrderStatus.EM_PRODUCAO,
}

# Situacoes que ainda ocupam a fila da cozinha.
ACTIVE_STATUSES: tuple[OrderStatus, ...] = (OrderStatus.EM_ESPERA, OrderStatus.EM_PRODUCAO)


class AttendanceStatus(str, Enum):
    """Validacao manual da coordenacao. Toda presenca nasce pendente."""

    PENDENTE = "pendente"
    APROVADO = "aprovado"
    REPROVADO = "reprovado"

    @property
    def label(self) -> str:
        return _ATTENDANCE_STATUS_LABELS[self]


_ATTENDANCE_STATUS_LABELS: dict[AttendanceStatus, str] = {
    AttendanceStatus.PENDENTE: "Pendente",
    AttendanceStatus.APROVADO: "Aprovado",
    AttendanceStatus.REPROVADO: "Reprovado",
}
