"""Calculo de distancia geografica. Nenhuma regra de negocio aqui."""
from __future__ import annotations

from math import asin, cos, radians, sin, sqrt
from typing import Final

EARTH_RADIUS_M: Final[int] = 6_371_000

# Mutirao de Pizza IX EJC Paraiso - R. Joao Gomes, 157, Belo Horizonte/MG.
# ATENCAO: coordenadas aproximadas pelo bairro. Abrir o endereco no Google Maps,
# clicar com o botao direito no ponto exato e substituir os dois valores abaixo.
EVENT_LAT: Final[float] = -19.917805801503107
EVENT_LNG: Final[float] = -43.90589629002067


def distance_m(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Distancia em metros entre dois pontos (formula de Haversine)."""
    dlat = radians(lat2 - lat1)
    dlng = radians(lng2 - lng1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlng / 2) ** 2
    return 2 * EARTH_RADIUS_M * asin(sqrt(a))


def distance_from_event(lat: float, lng: float) -> float:
    """Distancia do ponto ate o local do evento, em metros."""
    return distance_m(lat, lng, EVENT_LAT, EVENT_LNG)
