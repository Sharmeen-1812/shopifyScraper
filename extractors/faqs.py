from typing import List, Dict
from selectolax.parser import HTMLParser
from core.client import HttpClient
from core.utils import parse_jsonld, absolutize

FAQ_CANDIDATES = ["/pages/faq", "/pages/faqs", "/policies/faq", "/pages/help", "/pages/support", "/pages/faq-page"]

def _from_jsonld(html: HTMLParser) -> List[Dict[str, str]]:
    faqs: List[Dict[str, str]] = []
    for obj in parse_jsonld(html):
        t = obj.get("@type") or obj.get("@graph", [{}])[0].get("@type")
        # Accept plain or graph
        items = []
        if (isinstance(t, str) and t.lower() == "faqpage") or (isinstance(t, list) and "FAQPage" in t):
            items = obj.get("mainEntity") or obj.get("@graph", [{}])[0].get("mainEntity") or []
        for q in items or []:
            question = q.get("name") or q.get("question") or ""
            ans_obj = q.get("acceptedAnswer") or {}
            answer = ans_obj.get("text") or ans_obj.get("answer") or ""
            if question and answer:
                faqs.append({"q": question.strip(), "a": HTMLParser(answer).text(strip=True), "url": None})
    return faqs

def _from_single_page(html: HTMLParser, page_url: str) -> List[Dict[str, str]]:
    faqs: List[Dict[str, str]] = []
    # Common patterns: <details><summary>Q</summary><p>A</p></details>, headings + content, accordions
    # 1) details/summary
    for d in html.css("details"):
        summary = d.css_first("summary")
        if summary:
            q = summary.text(strip=True)
            a = " ".join([n.text(strip=True) for n in d.css("p, div, li")])
            if q and a:
                faqs.append({"q": q, "a": a, "url": page_url})
    # 2) heading blocks
    heads = html.css("h2, h3, h4, .faq-question, .accordion__title")
    for h in heads:
        q = h.text(strip=True)
        if not q:
            continue
        # next siblings’ text
        a_nodes = []
        sib = h.next
        steps = 0
        while sib is not None and steps < 6:
            if sib.tag in ("p", "div", "li"):
                a_nodes.append(sib.text(strip=True))
            sib = sib.next
            steps += 1
        a = " ".join([t for t in a_nodes if t])
        if q and a:
            faqs.append({"q": q, "a": a, "url": page_url})
    # de-dupe by (q,a)
    seen = set()
    uniq = []
    for item in faqs:
        key = (item["q"], item["a"])
        if key not in seen:
            uniq.append(item)
            seen.add(key)
    return uniq

async def extract_faqs(client: HttpClient, home_html: HTMLParser) -> List[Dict[str, str]]:
    # 1) Try JSON-LD on homepage
    faqs = _from_jsonld(home_html)
    if faqs:
        return faqs

    # 2) Find explicit FAQ links from nav/footer
    faq_urls = []
    for a in home_html.css("a[href]"):
        href = a.attributes.get("href", "")
        label = a.text(strip=True).lower()
        if any(k in href for k in ["/faq", "/faqs"]) or "faq" in label:
            faq_urls.append(absolutize(client.base_url, href))
    faq_urls.extend([client._abs(c) for c in FAQ_CANDIDATES])
    faq_urls = list(dict.fromkeys(faq_urls))  # dedupe preserve order

    # 3) Fetch and parse
    for url in faq_urls[:6]:  # limit
        html_txt = await client.get(url)
        if not html_txt:
            continue
        html = HTMLParser(html_txt)
        from_ld = _from_jsonld(html)
        if from_ld:
            return [{"q": x["q"], "a": x["a"], "url": url} for x in from_ld]
        page_faqs = _from_single_page(html, url)
        if page_faqs:
            return page_faqs

    return []
