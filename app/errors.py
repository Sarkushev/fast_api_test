"""Собственные исключения API. Каждое превращается в JSON-ответ с нужным HTTP-кодом."""


class ApiError(Exception):
    """Базовая ошибка API: HTTP-код, машинный код ошибки и сообщение для клиента."""

    status = 500
    code = "internal_error"

    def __init__(self, message, status=None, code=None):
        super().__init__(message)
        self.message = message
        if status is not None:
            self.status = status
        if code is not None:
            self.code = code


class BadGateway(ApiError):
    """502: внешний сервис ответил, но ответ ошибочный или непонятный."""

    status = 502
    code = "bad_gateway"


class ServiceUnavailable(ApiError):
    """503: внешний сервис недоступен (нет соединения)."""

    status = 503
    code = "service_unavailable"


class GatewayTimeout(ApiError):
    """504: внешний сервис не ответил за отведённое время."""

    status = 504
    code = "gateway_timeout"
