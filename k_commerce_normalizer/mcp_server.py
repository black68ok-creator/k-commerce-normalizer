"""MCP server exposing the K-Commerce normalizer (stdio by default, or streamable-http).

Run:  python -m k_commerce_normalizer.mcp_server            # stdio
      python -m k_commerce_normalizer.mcp_server --http     # streamable HTTP on :8765/mcp
"""
from __future__ import annotations

import sys
from typing import Any

from mcp.server.mcpserver import MCPServer

from . import __version__
from .engine import compare_unit_prices, normalize, normalize_batch

mcp = MCPServer(
    name="k-commerce-normalizer",
    version=__version__,
    instructions="Normalize messy Korean e-commerce / K-Beauty product titles into structured JSON "
                 "(brand, clean name, English SEO title, volumes, refills/freebies, unit price).",
)


@mcp.tool()
def normalize_kcommerce_title(title: str, price_krw: float | None = None) -> dict[str, Any]:
    """Normalize one Korean e-commerce product title (optionally with KRW price)."""
    return normalize(title, price_krw)


@mcp.tool()
def normalize_kcommerce_batch(items: list[dict[str, Any] | str]) -> dict[str, Any]:
    """Normalize up to 500 titles. Each item is a title string or {"title": ..., "price_krw": ...}."""
    results = normalize_batch(items)
    return {"count": len(results), "results": results}


@mcp.tool()
def compare_kcommerce_unit_prices(items: list[dict[str, Any] | str], include_bonus: bool = True) -> dict[str, Any]:
    """Rank product listings by unit price (KRW per 100ml/100g), cheapest first.

    Each item needs a title and price_krw. include_bonus=True counts refills/freebies in the volume.
    """
    return compare_unit_prices(items, include_bonus=include_bonus)


def main() -> None:
    if "--http" in sys.argv:
        mcp.run(transport="streamable-http", host="0.0.0.0", port=8765)
    else:
        mcp.run()


if __name__ == "__main__":
    main()
