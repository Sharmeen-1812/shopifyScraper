from typing import Dict, List
from core.utils import extract_emails, extract_phones
from selectolax.parser import HTMLParser

def extract_contacts(homepage_text: str, html: HTMLParser) -> Dict[str, List[str]]:
    emails = extract_emails(homepage_text)
    phones = extract_phones(homepage_text)

    # Also scan mailto: and tel: anchors (sometimes not rendered in visible text)
    for a in html.css("a[href^='mailto:']"):
        emails.append(a.attributes.get("href").replace("mailto:", "").strip())
    for a in html.css("a[href^='tel:']"):
        phones.append(a.attributes.get("href").replace("tel:", "").strip())

    # dedupe & normalize light
    emails = sorted({e.strip() for e in emails if "@" in e})
    phones = sorted({p.strip() for p in phones})

    # try to find a contact page link
    contact_pages = []
    for a in html.css("a[href]"):
        href = a.attributes.get("href", "")
        t = a.text(strip=True).lower()
        if "contact" in href or "contact" in t or "support" in t or "help" in t:
            contact_pages.append(href)

    return {"emails": emails, "phones": phones, "contact_pages": sorted(set(contact_pages))}
