"""Apify actor entrypoint: reads actor input, pushes normalized results to the default dataset.

Input: {"items": [{"title": "...", "price_krw": 12345}, ...]}  or {"titles": ["...", ...]}
Without the Apify environment it falls back to local ./input.json and ./output.json.
"""
from __future__ import annotations

import asyncio
import json
import os

from .engine import normalize_batch


def _items(inp: dict) -> list:
    return list(inp.get("items") or []) + list(inp.get("titles") or [])


async def _run_apify() -> None:
    from apify import Actor  # type: ignore

    async with Actor:
        inp = await Actor.get_input() or {}
        results = normalize_batch(_items(inp))
        await Actor.push_data(results)


def main() -> None:
    if os.environ.get("APIFY_IS_AT_HOME"):
        asyncio.run(_run_apify())
        return
    with open("input.json", encoding="utf-8") as f:
        inp = json.load(f)
    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(normalize_batch(_items(inp)), f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
