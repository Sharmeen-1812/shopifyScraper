from typing import List, Dict, Any
from core.client import HttpClient

def _normalize_product(p: Dict[str, Any], base_url: str) -> Dict[str, Any]:
    variants = p.get("variants", []) or []
    prices = []
    for v in variants:
        try:
            prices.append(float(v.get("price")))  # may raise
        except Exception:
            pass
    images = [img.get("src") for img in (p.get("images") or []) if img.get("src")]
    return {
        "id": p.get("id"),
        "title": p.get("title"),
        "handle": p.get("handle"),
        "vendor": p.get("vendor"),
        "product_type": p.get("product_type"),
        "tags": p.get("tags") or [],
        "url": f"{base_url.rstrip('/')}/products/{p.get('handle')}" if p.get("handle") else None,
        "price_min": min(prices) if prices else None,
        "price_max": max(prices) if prices else None,
        "images": images,
        "variants": [
            {
                "id": v.get("id"),
                "title": v.get("title"),
                "sku": v.get("sku"),
                "price": v.get("price"),
                "available": v.get("available"),
            } for v in variants
        ],
    }

async def extract_products(client: HttpClient) -> List[Dict[str, Any]]:
    products: List[Dict[str, Any]] = []
    seen = set()
    # classic page param
    page = 1
    while True:
        data = await client.get(f"/products.json?limit=250&page={page}", as_json=True)
        if not data or not data.get("products"):
            break
        for p in data["products"]:
            pid = p.get("id")
            if pid in seen:
                continue
            seen.add(pid)
            products.append(_normalize_product(p, client.base_url))
        page += 1

    # if empty, fallback to /collections/all crawl is possible via links extractor (optional extension)
    return products
