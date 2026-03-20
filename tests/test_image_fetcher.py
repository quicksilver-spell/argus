import pytest
import respx
import httpx
from pathlib import Path


@pytest.mark.asyncio
@respx.mock
async def test_download_icon_saves_file(tmp_path):
    respx.get("https://example.com/icon.png").mock(
        return_value=httpx.Response(200, content=b"fake_image_bytes")
    )
    from services.image_fetcher import download_icon
    result = await download_icon("https://example.com/icon.png", "com.test.app", base_dir=tmp_path)

    saved = tmp_path / "com.test.app" / "icon.png"
    assert saved.exists()
    assert saved.read_bytes() == b"fake_image_bytes"
    assert result == str(saved)


@pytest.mark.asyncio
@respx.mock
async def test_download_icon_skips_if_exists(tmp_path):
    icon_path = tmp_path / "com.test.app" / "icon.png"
    icon_path.parent.mkdir(parents=True)
    icon_path.write_bytes(b"existing_bytes")

    from services.image_fetcher import download_icon
    result = await download_icon("https://example.com/icon.png", "com.test.app", base_dir=tmp_path)

    assert respx.calls.call_count == 0
    assert result == str(icon_path)


@pytest.mark.asyncio
@respx.mock
async def test_download_screenshots_returns_paths(tmp_path):
    respx.get("https://example.com/ss1.png").mock(
        return_value=httpx.Response(200, content=b"ss1")
    )
    respx.get("https://example.com/ss2.png").mock(
        return_value=httpx.Response(200, content=b"ss2")
    )
    from services.image_fetcher import download_screenshots
    urls = ["https://example.com/ss1.png", "https://example.com/ss2.png"]
    paths = await download_screenshots(urls, "com.test.app", base_dir=tmp_path)

    assert len(paths) == 2
    for p in paths:
        assert Path(p).exists()
