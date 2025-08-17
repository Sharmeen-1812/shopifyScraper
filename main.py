from fastapi import FastAPI
from api.app import router as api_router

app = FastAPI(title="Shopify Brand Context API")
app.include_router(api_router)
