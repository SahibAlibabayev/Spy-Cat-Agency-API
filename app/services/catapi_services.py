import httpx
from app.core.config import settings

async def validate_breed(breed: str) -> bool:
    url = f"{settings.THECATAPI_BASE}/breeds/search"
    headers = {}
    if settings.THECATAPI_KEY:
        headers["x-api-key"] = settings.THECATAPI_KEY
    params = {"q": breed}
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(url, params=params, headers=headers)
        r.raise_for_status()
        data = r.json()
        return any(item.get("name", "").lower() == breed.lower() or item.get("id", "").lower() == breed.lower() for item in data)







