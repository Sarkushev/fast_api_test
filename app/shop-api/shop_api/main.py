from fastapi import FastAPI
from shop_api.routes import router as shop_router

app = FastAPI()

app.include_router(shop_router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Shop API!"}