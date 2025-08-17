import json
import re
from urllib.parse import urljoin
from bs4 import BeautifulSoup

def extract_emails(text: str):
    return list(set(re.findall(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", text)))

def extract_phones(text: str):
    return list(set(re.findall(r"(?:\+?\d[\d \-\(\)]{7,}\d)", text)))

def text_preview_from_html(html: str, max_chars: int = 200) -> str:
    """
    Extracts plain text from HTML and returns a short preview snippet.
    """
    try:
        soup = BeautifulSoup(html, "html.parser")
        text = soup.get_text(separator=" ", strip=True)
        return text[:max_chars] + ("..." if len(text) > max_chars else "")
    except Exception:
        return ""

def parse_jsonld(html: str):
    """Extract JSON-LD blocks from HTML (for schema.org, Shopify metadata, etc.)"""
    blocks = re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html, re.DOTALL | re.IGNORECASE)
    out = []
    for block in blocks:
        try:
            data = json.loads(block.strip())
            out.append(data)
        except json.JSONDecodeError:
            continue
    return out

def absolutize(base_url: str, link: str) -> str:
    """Turn relative links into absolute URLs"""
    return urljoin(base_url, link)