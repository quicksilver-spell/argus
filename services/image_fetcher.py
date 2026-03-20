import asyncio
import hashlib
from pathlib import Path
import httpx

DEFAULT_BASE_DIR = Path("/app/storage/images")


async def download_icon(url: str, app_id: str, base_dir: Path = DEFAULT_BASE_DIR) -> str:
    dest = base_dir / app_id / "icon.png"
    if dest.exists():
        return str(dest)
    return await _download(url, dest)


async def download_screenshots(urls: list[str], app_id: str, base_dir: Path = DEFAULT_BASE_DIR) -> list[str]:
    tasks = [_download_screenshot(url, app_id, base_dir) for url in urls]
    return await asyncio.gather(*tasks)


async def _download_screenshot(url: str, app_id: str, base_dir: Path) -> str:
    filename = hashlib.md5(url.encode()).hexdigest() + ".png"
    dest = base_dir / app_id / "screenshots" / filename
    if dest.exists():
        return str(dest)
    return await _download(url, dest)


async def _download(url: str, dest: Path) -> str:
    dest.parent.mkdir(parents=True, exist_ok=True)
    async with httpx.AsyncClient() as client:
        resp = await client.get(url)
        resp.raise_for_status()
        dest.write_bytes(resp.content)
    return str(dest)
