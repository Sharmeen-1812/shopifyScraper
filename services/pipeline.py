import asyncio
from functools import lru_cache
from .cache_store import get_from_cache, save_to_cache
from core.client import HttpClient
from extractors.products import extract_products
from extractors.policies import extract_policies
from extractors.socials import extract_socials
from extractors.contact import extract_contacts
from extractors.brand import extract_brand
from extractors.faqs import extract_faqs
from selectolax.parser import HTMLParser

# --- simple in-memory cache ---
CACHE = {}


async def build_brand_context(base_url: str):
    # 1. Check cache
    cached = get_from_cache(base_url)
    if cached:
        return cached

    # 2. Fetch & process
    client = HttpClient(base_url)
    homepage = await client.get("/")
    if not homepage:
        return None
    
    html = HTMLParser(homepage)

    products_task = extract_products(client)
    policies_task = extract_policies(client)
    faqs_task = extract_faqs(client, html)

    socials = extract_socials(html)
    contacts = extract_contacts(homepage)
    about = extract_brand(html, client)

    products, policies, faqs = await asyncio.gather(
        products_task, policies_task, faqs_task
    )

    await client.close()

    result = {
        "brand": {
            "domain": base_url,
            "description": about,
            "contacts": contacts,
            "socials": socials,
            "policies": policies,
            "products": {"catalog": products},
            "faqs": faqs
        }
    }

    # 3. Save to cache
    save_to_cache(base_url, result)
    return result
