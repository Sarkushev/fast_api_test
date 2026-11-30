# Shop API

This project is a simple Shop API built using FastAPI. It provides endpoints for managing products and orders in a shop.

## Project Structure

```
shop-api
├── shop_api
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── routes.py
│   └── utils.py
├── tests
│   ├── __init__.py
│   └── test_routes.py
├── requirements.txt
├── pytest.ini
├── .gitignore
└── README.md
```

## Setup Instructions

1. **Clone the repository:**
   ```
   git clone <repository-url>
   cd shop-api
   ```

2. **Create a virtual environment:**
   ```
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - On Windows:
     ```
     .\venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```
     source venv/bin/activate
     ```

4. **Install the required packages:**
   ```
   pip install -r requirements.txt
   ```

## Running the Application

To run the application, use the following command:

```
uvicorn shop_api.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

## Testing

To run the tests, use the following command:

```
pytest -v
```

For generating a test report in HTML format, use:

```
pytest --html=report.html --self-contained-html
```

## License

This project is licensed under the MIT License. See the LICENSE file for more details.