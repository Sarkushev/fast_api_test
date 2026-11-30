"""Клиент внешнего сервиса курсов валют.

Ошибки внешнего сервиса превращаются в понятные коды ответа нашего API:

* нет соединения                      -> 503 Service Unavailable
* сервис не ответил вовремя           -> 504 Gateway Timeout
* сервис ответил ошибкой или «мусором» -> 502 Bad Gateway
"""
import os

import httpx

from .errors import BadGateway, GatewayTimeout, ServiceUnavailable

RATES_URL = os.getenv("RATES_URL", "http://127.0.0.1:9000/latest")
TIMEOUT = 3.0


def fetch_rate(currency):
    """Возвращает, сколько единиц ``currency`` стоит 1 сом."""
    try:
        response = httpx.get(
            RATES_URL, params={"base": "KGS", "symbols": currency}, timeout=TIMEOUT
        )
    except httpx.TimeoutException:
        raise GatewayTimeout("Сервис курсов валют не ответил вовремя")
    except httpx.RequestError:
        raise ServiceUnavailable("Сервис курсов валют недоступен")

    if response.status_code != 200:
        raise BadGateway("Сервис курсов валют вернул ошибку")

    try:
        rate = float(response.json()["rates"][currency])
    except (ValueError, KeyError, TypeError):
        raise BadGateway("Сервис курсов валют вернул некорректный ответ")

    if rate <= 0:
        raise BadGateway("Сервис курсов валют вернул некорректный курс")
    return rate
