from typing import Dict, List
from selectolax.parser import HTMLParser
from core.utils import absolutize

KEYWORDS = {
    "order_tracking": ["track", "order status", "order tracking", "track order", "where is my order"],
    "blog": ["blog"],
    "help_center": ["help center", "support", "help"],
    "faq": ["faq", "faqs"],
    "shipping": ["shipping", "delivery"],
    "returns": ["returns", "return", "refund"],
    "contact_us": ["contact", "contact us"],
}

def extract_important_links(html: HTMLParser, base_url: str) -> Dict[str, List[str]]:
    out = {k: [] for k in KEYWORDS}
    for a in html.css("a[href]"):
        href = a.attributes.get("href", "")
        text = a.text(strip=True).lower()
        for key, words in KEYWORDS.items():
            if any(w in href.lower() or w in text for w in words):
                out[key].append(absolutize(base_url, href))
    # dedupe
    for k in out:
        out[k] = list(dict.fromkeys(out[k]))
    return out
