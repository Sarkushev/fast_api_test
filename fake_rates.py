"""Учебный «внешний сервис курсов валют» для ручной проверки.

Запуск:   uvicorn fake_rates:app --port 9000
Остановите его, чтобы увидеть ответ 503 на /products/1/price.
"""
from fastapi import FastAPI, Query

app = FastAPI(title="Fake rates service")

RATES = {"USD": 0.0114, "EUR": 0.0105, "RUB": 1.05}


@app.get("/latest")
def latest(base: str = "KGS", symbols: str = Query("USD")):
    return {"base": base, "rates": {s: RATES[s] for s in symbols.split(",") if s in RATES}}
