from pydantic import BaseModel, HttpUrl
from typing import List, Dict, Optional

class Req(BaseModel):
    website_url: HttpUrl

class Product(BaseModel):
    id: str
    title: str
    handle: str
    vendor: Optional[str]
    product_type: Optional[str]
    tags: List[str]
    url: str

class Policies(BaseModel):
    privacy: Optional[dict]
    refund: Optional[dict]
    shipping: Optional[dict]
    terms: Optional[dict]

class BrandContext(BaseModel):
    domain: str
    description: Optional[str]
    contacts: Dict
    socials: Dict
    policies: Policies
    products: Dict
    faqs: Optional[List[Dict]]
