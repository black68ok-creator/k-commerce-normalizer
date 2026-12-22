"""FastAPI REST API for the K-Commerce normalizer.

Auth: if env KCN_API_KEYS is set (comma-separated license/API keys, e.g. keys issued via
Polar/Creem license-key benefits), every /v1/* request must send a matching key in the
X-API-Key header or "Authorization: Bearer <key>". If KCN_API_KEYS is empty, auth is disabled
(development mode). /health is always public.
"""
from __future__ import annotations

import hmac
import os
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from . import __version__
from .engine import MAX_BATCH_SIZE, NormalizerError, compare_unit_prices, normalize, normalize_batch

app = FastAPI(
    title="K-Commerce Product Name Normalizer API",
    version=__version__,
    description="Normalize messy Korean e-commerce / K-Beauty product titles into structured JSON.",
)


class Item(BaseModel):
    title: str = Field(..., max_length=500, description="Product title as shown on the marketplace")
    price_krw: float | str | None = Field(None, description="Optional selling price in KRW")


class BatchRequest(BaseModel):
    items: list[Item | str] = Field(..., max_length=MAX_BATCH_SIZE)


class CompareRequest(BaseModel):
    items: list[Item | str] = Field(..., max_length=MAX_BATCH_SIZE)
    include_bonus: bool = True


def _configured_keys() -> list[str]:
    return [k.strip() for k in os.environ.get("KCN_API_KEYS", "").split(",") if k.strip()]


def _extract_key(request: Request) -> str | None:
    key = request.headers.get("x-api-key")
    if key:
        return key.strip()
    auth = request.headers.get("authorization", "")
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()
    return None


async def require_api_key(request: Request) -> None:
    keys = _configured_keys()
    if not keys:
        return
    supplied = _extract_key(request)
    if supplied and any(hmac.compare_digest(supplied, k) for k in keys):
        return
    raise HTTPException(status_code=401, detail="Invalid or missing API key")


@app.get("/health")
async def health() -> dict[str, Any]:
    return {"status": "ok", "version": __version__, "auth_enabled": bool(_configured_keys()),
            "max_batch_size": MAX_BATCH_SIZE}


@app.post("/v1/normalize", dependencies=[Depends(require_api_key)])
async def api_normalize(req: Item) -> dict[str, Any]:
    try:
        return normalize(req.title, req.price_krw)
    except NormalizerError as e:
        raise HTTPException(status_code=422, detail=str(e))


def _dump(items: list) -> list:
    return [i if isinstance(i, str) else i.model_dump() for i in items]


@app.post("/v1/normalize/batch", dependencies=[Depends(require_api_key)])
async def api_normalize_batch(req: BatchRequest) -> dict[str, Any]:
    try:
        results = normalize_batch(_dump(req.items))
    except NormalizerError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return {"count": len(results), "results": results}


@app.post("/v1/compare", dependencies=[Depends(require_api_key)])
async def api_compare(req: CompareRequest) -> dict[str, Any]:
    try:
        return compare_unit_prices(_dump(req.items), include_bonus=req.include_bonus)
    except NormalizerError as e:
        raise HTTPException(status_code=422, detail=str(e))


@app.exception_handler(NormalizerError)
async def _norm_err(_: Request, exc: NormalizerError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(exc)})
