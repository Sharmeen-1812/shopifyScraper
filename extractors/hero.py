from typing import List
from selectolax.parser import HTMLParser
from core.utils import absolutize

def extract_hero_products(html: HTMLParser, base_url: str, limit: int = 12) -> List[str]:
    urls = []
    for a in html.css("a[href*='/products/']"):
        href = a.attributes.get("href")
        if not href:
            continue
        absu = absolutize(base_url, href)
        if absu not in urls:
            urls.append(absu)
        if len(urls) >= limit:
            break
    return urls
