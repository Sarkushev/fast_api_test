# Shop API (FastAPI)

Учебный API магазина: список и карточка товара, создание товара, цена в валюте
по курсу внешнего сервиса. Все ошибки возвращаются в едином JSON-формате.

| Метод и адрес | Назначение |
|---------------|------------|
| `GET /products` | LIST: список товаров, фильтры, поиск, пагинация |
| `GET /products/{id}` | DETAIL: карточка товара |
| `POST /products` | создание товара |
| `GET /products/{id}/price?currency=USD` | цена в валюте (внешний сервис курсов) |
| `GET /health` | проверка работы |

Документация создаётся автоматически: Swagger UI `/docs`, ReDoc `/redoc`, схема `/openapi.json`.

## Установка (Windows PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Запуск API
```powershell
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```
Откройте http://127.0.0.1:8000/docs (здесь делаются скриншоты LIST и DETAIL).

Чтобы работал `/products/1/price`, во втором окне PowerShell запустите учебный сервис курсов:
```powershell
.\venv\Scripts\python.exe -m uvicorn fake_rates:app --port 9000
```
Остановите его, и тот же запрос вернёт 503.

## Тесты и отчёты
```powershell
.\venv\Scripts\python.exe -m pytest -v
.\venv\Scripts\python.exe -m pytest --html=report.html --self-contained-html
.\venv\Scripts\python.exe make_test_docs.py
```
`report.html` — отчёт pytest-html (с колонкой «Описание»), `TEST_CASES.md` — таблица всех тестов.
Только положительные или только отрицательные: `-m positive` / `-m negative`.
