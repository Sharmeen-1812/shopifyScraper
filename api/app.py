from fastapi import FastAPI, HTTPException
from services.pipeline import build_brand_context

app = FastAPI()

@app.get("/scrape")
async def scrape_shopify_store(url: str):
    try:
        result = await build_brand_context(url)
        if not result:
            raise HTTPException(status_code=401, detail="Website not found or inaccessible")
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
