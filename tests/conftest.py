"""Общие фикстуры: клиент API, сброс данных и подмена внешнего сервиса курсов."""
import httpx
import pytest
from fastapi.testclient import TestClient

from app import data, rates
from app.main import app

DEFAULT_RATES = {"rates": {"USD": 0.01, "EUR": 0.009, "RUB": 1.05}}


@pytest.fixture(autouse=True)
def reset_data():
    """Перед каждым тестом возвращает товары к начальному набору из 12 штук."""
    data.reset()
    yield
    data.reset()


@pytest.fixture
def client():
    """Клиент API. raise_server_exceptions=False нужен, чтобы видеть ответ 500, а не исключение."""
    return TestClient(app, raise_server_exceptions=False)


class FakeUpstream:
    """Подмена httpx.get: тест решает, что «ответит» внешний сервис курсов."""

    def __init__(self):
        self.calls = []
        self._action = lambda: httpx.Response(200, json=DEFAULT_RATES)

    def respond(self, status=200, json=None, content=None):
        if content is not None:
            self._action = lambda: httpx.Response(status, content=content)
        else:
            self._action = lambda: httpx.Response(status, json=json)

    def fail_with(self, exception):
        def action():
            raise exception
        self._action = action

    def __call__(self, url, params=None, timeout=None, **kwargs):
        self.calls.append({"url": url, "params": params, "timeout": timeout})
        return self._action()


@pytest.fixture
def upstream(monkeypatch):
    """Фиктивный внешний сервис курсов (по умолчанию отвечает 200 с курсами USD, EUR, RUB)."""
    fake = FakeUpstream()
    monkeypatch.setattr(rates.httpx, "get", fake)
    return fake


# ---- колонка «Описание» в HTML-отчёте pytest-html (берётся из docstring теста) ----

def _html_major():
    try:
        import pytest_html
        return int(str(pytest_html.__version__).split(".")[0])
    except Exception:
        return 0


if _html_major() >= 4:
    def pytest_html_results_table_header(cells):
        cells.insert(2, "<th>Описание</th>")

    def pytest_html_results_table_row(report, cells):
        cells.insert(2, f"<td>{getattr(report, 'description', '')}</td>")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    function = getattr(item, "function", None)
    report.description = (function.__doc__ or "").strip() if function else ""
