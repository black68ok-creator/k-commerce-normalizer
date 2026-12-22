import asyncio
import json
import sys

import pytest
from fastapi.testclient import TestClient

from k_commerce_normalizer import MAX_BATCH_SIZE, compare_unit_prices, normalize, normalize_batch
from k_commerce_normalizer.api import app
from k_commerce_normalizer.brands import BRANDS
from k_commerce_normalizer.engine import NormalizerError
from cases import CASES

client = TestClient(app)


def test_brand_dictionary_size():
    assert len(BRANDS) >= 60


def test_health():
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_api_normalize():
    r = client.post("/v1/normalize", json={"title": "[단독기획] 라운드랩 독도 토너 500ml+200ml 증정 (1+1)", "price_krw": 18000})
    assert r.status_code == 200
    d = r.json()
    assert d["brand_en"] == "Round Lab" and d["total_volume_ml_or_g"] == 700
    assert d["unit_price_per_100"]["including_bonus"] == pytest.approx(2571.43)


def test_api_batch_strings_and_objects():
    items = [c[0] for c in CASES[:50]] + [{"title": c[0], "price_krw": c[1]} for c in CASES[50:]]
    r = client.post("/v1/normalize/batch", json={"items": items})
    assert r.status_code == 200
    d = r.json()
    assert d["count"] == len(CASES)
    assert all("error" not in x for x in d["results"])


def test_api_batch_limit():
    r = client.post("/v1/normalize/batch", json={"items": ["토너 100ml"] * (MAX_BATCH_SIZE + 1)})
    assert r.status_code == 422
    r = client.post("/v1/normalize/batch", json={"items": ["토너 100ml"] * MAX_BATCH_SIZE})
    assert r.status_code == 200 and r.json()["count"] == MAX_BATCH_SIZE


def test_batch_engine_errors_and_limit():
    with pytest.raises(NormalizerError):
        normalize_batch(["a"] * 501)
    res = normalize_batch([{"no_title": 1}, "라운드랩 독도 토너 500ml", {"title": "x", "price_krw": -5}])
    assert "error" in res[0] and res[1]["brand_ko"] == "라운드랩" and "error" in res[2]
    with pytest.raises(NormalizerError):
        normalize("가" * 501)
    with pytest.raises(NormalizerError):
        normalize(123)  # type: ignore[arg-type]


def test_api_compare_and_engine_compare():
    items = [
        {"title": "라운드랩 독도 토너 500ml", "price_krw": 20000},
        {"title": "[단독기획] 라운드랩 독도 토너 500ml+200ml 증정 (1+1)", "price_krw": 18000},
        {"title": "라운드랩 독도 토너", "price_krw": 9000},
    ]
    r = client.post("/v1/compare", json={"items": items})
    assert r.status_code == 200
    d = r.json()
    assert d["best_value"]["index"] == 1
    assert [x["rank"] for x in d["ranked"]] == [1, 2]
    assert len(d["unranked"]) == 1
    d2 = compare_unit_prices(items, include_bonus=False)
    assert d2["compared_on"] == "main_only"


def test_api_key_middleware(monkeypatch):
    monkeypatch.setenv("KCN_API_KEYS", "lic_test_key_1,lic_test_key_2")
    assert client.get("/health").status_code == 200
    assert client.post("/v1/normalize", json={"title": "토너 100ml"}).status_code == 401
    assert client.post("/v1/normalize", json={"title": "토너 100ml"}, headers={"X-API-Key": "wrong"}).status_code == 401
    assert client.post("/v1/normalize", json={"title": "토너 100ml"}, headers={"X-API-Key": "lic_test_key_2"}).status_code == 200
    assert client.post("/v1/normalize/batch", json={"items": ["토너 100ml"]},
                      headers={"Authorization": "Bearer lic_test_key_1"}).status_code == 200


def test_api_validation():
    assert client.post("/v1/normalize", json={"price_krw": 1}).status_code == 422
    assert client.post("/v1/normalize", json={"title": "토너", "price_krw": -1}).status_code == 422


def test_mcp_tools_inprocess():
    from mcp import Client
    from k_commerce_normalizer.mcp_server import mcp

    async def run():
        async with Client(mcp) as c:
            tools = await c.list_tools()
            names = sorted(t.name for t in tools.tools)
            r1 = await c.call_tool("normalize_kcommerce_title", {"title": "토리든 다이브인 세럼 50ml 리필기획 (+50ml 리필)", "price_krw": 22000})
            r2 = await c.call_tool("normalize_kcommerce_batch", {"items": [c0[0] for c0 in CASES[:20]]})
            r3 = await c.call_tool("compare_kcommerce_unit_prices", {"items": [
                {"title": "조선미녀 맑은쌀 선크림 50ml", "price_krw": 12000},
                {"title": "조선미녀 맑은쌀 선크림 50ml 2개입", "price_krw": 15000}]})
            return names, r1, r2, r3

    names, r1, r2, r3 = asyncio.run(run())
    assert names == ["compare_kcommerce_unit_prices", "normalize_kcommerce_batch", "normalize_kcommerce_title"]
    d1 = r1.structured_content
    d1 = d1.get("result", d1)
    assert d1["brand_en"] == "Torriden" and d1["total_volume_ml_or_g"] == 100
    d2 = r2.structured_content
    d2 = d2.get("result", d2)
    assert d2["count"] == 20
    d3 = r3.structured_content
    d3 = d3.get("result", d3)
    assert d3["best_value"]["index"] == 1


def test_mcp_stdio_subprocess():
    from mcp import Client, StdioServerParameters

    async def run():
        params = StdioServerParameters(command=sys.executable, args=["-m", "k_commerce_normalizer.mcp_server"])
        async with Client(params) as c:
            tools = await c.list_tools()
            res = await c.call_tool("normalize_kcommerce_title", {"title": "설화수 윤조에센스 6세대 90ml 본품 + 견본 3종"})
            return [t.name for t in tools.tools], res

    names, res = asyncio.run(run())
    assert len(names) == 3
    d = res.structured_content
    d = d.get("result", d)
    assert d["brand_en"] == "Sulwhasoo" and d["bonus_items"][0]["count"] == 3


def test_cli():
    import subprocess
    out = subprocess.run([sys.executable, "-m", "k_commerce_normalizer", "라운드랩 독도 토너 500ml", "15000"],
                         capture_output=True, text=True, check=True).stdout
    assert json.loads(out)["unit_price_per_100"]["main_only"] == 3000.0
