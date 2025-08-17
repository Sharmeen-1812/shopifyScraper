from typing import Dict, Any
from selectolax.parser import HTMLParser
from core.utils import parse_jsonld, absolutize

def extract_brand(html: HTMLParser, base_url: str) -> Dict[str, Any]:
    name = None
    logo = None
    description = None

    # Ensure parse_jsonld gets a string, not HTMLParser
    raw_html = html.html if hasattr(html, "html") else str(html)

    # JSON-LD Organization
    for obj in parse_jsonld(raw_html):
        t = obj.get("@type")
        if t == "Organization" or (isinstance(t, list) and "Organization" in t):
            name = name or obj.get("name")
            logo_obj = obj.get("logo")
            if isinstance(logo_obj, dict):
                logo = logo or logo_obj.get("url")
            elif isinstance(logo_obj, str):
                logo = logo or logo_obj
        if t == "WebSite" and obj.get("name"):
            name = name or obj.get("name")

    # Meta description
    if not description:
        m = html.css_first("meta[name='description']")
        description = m.attributes.get("content") if m else None

    # About link text fallback
    if not description:
        about_link = html.css_first("a[href*='about']")
        if about_link:
            description = about_link.text(strip=True)

    # Brand name fallback: title tag
    if not name:
        t = html.css_first("title")
        if t:
            name = t.text(strip=True).split("|")[0].strip()

    # absolutize logo
    if logo and not logo.startswith("http"):
        logo = absolutize(base_url, logo)

    return {"name": name, "logo": logo, "description": description}
