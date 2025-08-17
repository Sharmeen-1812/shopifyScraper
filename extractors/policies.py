from typing import Dict, Optional
from selectolax.parser import HTMLParser
from core.client import HttpClient
from core.utils import text_preview_from_html

CANDIDATES = {
    "privacy": ["/policies/privacy-policy", "/pages/privacy-policy", "/pages/privacy"],
    "refund":  ["/policies/refund-policy", "/pages/refund-policy", "/pages/returns", "/pages/return-policy"],
    "shipping":["/policies/shipping-policy", "/pages/shipping", "/pages/shipping-policy"],
    "terms":   ["/policies/terms-of-service", "/pages/terms", "/pages/terms-of-service"],
}

async def _try_policy(client: HttpClient, path: str) -> Optional[Dict]:
    html_txt = await client.get(path)
    if not html_txt:
        return None
    preview = text_preview_from_html(html_txt)  # ✅ now using raw HTML string
    return {"url": client._abs(path), "text_preview": preview}

async def extract_policies(client: HttpClient) -> Dict[str, Dict]:
    out: Dict[str, Dict] = {}
    # try policies.json first (when available)
    pj = await client.get("/policies.json", as_json=True)
    if pj and isinstance(pj, dict):
        # structure varies; keep simple
        for key in ["privacy_policy", "refund_policy", "shipping_policy", "terms_of_service"]:
            block = pj.get(key)
            if block and block.get("url"):
                out_key = "privacy" if "privacy" in key else "refund" if "refund" in key else "shipping" if "shipping" in key else "terms"
                out[out_key] = {"url": block["url"], "text_preview": (block.get("body") or "")[:1000]}
    # fallback to known paths
    for k, paths in CANDIDATES.items():
        if k in out:
            continue
        for p in paths:
            got = await _try_policy(client, p)
            if got:
                out[k] = got
                break
    return out
