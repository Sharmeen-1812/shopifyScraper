import httpx

class HttpClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.client = httpx.AsyncClient(headers={"User-Agent": "Mozilla/5.0"})
    
    async def get(self, path: str, as_json=False):
        try:
            url = path if path.startswith("http") else self.base_url + path
            resp = await self.client.get(url, timeout=10.0)
            if resp.status_code != 200:
                return None
            return resp.json() if as_json else resp.text
        except Exception:
            return None

    async def close(self):
        await self.client.aclose()
