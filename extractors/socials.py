from typing import Dict
from selectolax.parser import HTMLParser

SOCIAL_KEYS = {
    "instagram.com": "instagram",
    "facebook.com": "facebook",
    "tiktok.com": "tiktok",
    "youtube.com": "youtube",
    "pinterest.com": "pinterest",
    "twitter.com": "x",
    "x.com": "x",
    "linkedin.com": "linkedin",
}

def extract_socials(html: HTMLParser) -> Dict[str, str]:
    socials: Dict[str, str] = {}
    # Prefer footer links first (more stable), then anywhere
    nodes = html.css("footer a[href]") + html.css("a[href]")
    for a in nodes:
        href = a.attributes.get("href", "")
        for host, key in SOCIAL_KEYS.items():
            if host in href and key not in socials:
                socials[key] = href
    return socials
