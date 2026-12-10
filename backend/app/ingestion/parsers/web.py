"""Web page → main text with httpx + trafilatura (milestone 2).

Rules from the design: respect robots.txt, rate-limit, only scrape sites you
own or have permission to use."""

import httpx
import trafilatura

from app.ingestion.chunking import PageText

USER_AGENT = "RAG-Testbench/0.1 (+internal test bench)"


async def fetch_page(url: str) -> tuple[str | None, list[PageText]]:
    # TODO(milestone 2): robots.txt check, per-host rate limit, crawl_depth,
    # include/exclude patterns, Playwright fallback for JS-heavy pages.
    async with httpx.AsyncClient(headers={"User-Agent": USER_AGENT}, timeout=20) as client:
        resp = await client.get(url, follow_redirects=True)
        resp.raise_for_status()
    text = trafilatura.extract(resp.text) or ""
    meta = trafilatura.extract_metadata(resp.text)
    if not text.strip():
        raise ValueError("no main text found on page")
    return (meta.title if meta else None), [PageText(None, text)]
