#!/usr/bin/env bash
# Live smoke test: starts REST API + MCP streamable-HTTP server, exercises them, then stops them.
set -u
cd "$(dirname "$0")"
PY=.venv/bin/python
KCN_API_KEYS=smoke-test-key $PY -m uvicorn k_commerce_normalizer.api:app --port 8077 >/tmp/kcn_api.log 2>&1 &
API_PID=$!
$PY -m k_commerce_normalizer.mcp_server --http >/tmp/kcn_mcp.log 2>&1 &
MCP_PID=$!
sleep 4
echo "== /health"; curl -s localhost:8077/health; echo
echo "== /v1/normalize without key (expect 401)"; curl -s -o /dev/null -w "%{http_code}\n" -X POST localhost:8077/v1/normalize -H 'Content-Type: application/json' -d '{"title":"x"}'
echo "== /v1/normalize"; curl -s -X POST localhost:8077/v1/normalize -H 'Content-Type: application/json' -H 'X-API-Key: smoke-test-key' -d '{"title":"[단독기획] 라운드랩 독도 토너 500ml+200ml 증정 (1+1)","price_krw":18000}'; echo
echo "== /v1/normalize/batch (Bearer)"; curl -s -X POST localhost:8077/v1/normalize/batch -H 'Content-Type: application/json' -H 'Authorization: Bearer smoke-test-key' -d '{"items":["토리든 다이브인 세럼 50ml 리필기획 (+50ml 리필)",{"title":"[최저가] 조선미녀 맑은쌀 선크림 50ml 2개입 + 미니 10ml","price_krw":15000}]}' | $PY -c 'import json,sys; d=json.load(sys.stdin); print("count", d["count"], [(r["brand_en"], r["total_volume_ml_or_g"]) for r in d["results"]])'
echo "== MCP over streamable HTTP"
$PY - <<'PY'
import asyncio
from mcp import Client
async def main():
    async with Client("http://localhost:8765/mcp") as c:
        tools = await c.list_tools()
        print("tools:", sorted(t.name for t in tools.tools))
        r = await c.call_tool("normalize_kcommerce_title", {"title": "설화수 윤조에센스 6세대 90ml 본품 + 견본 3종", "price_krw": 130000})
        d = r.structured_content; d = d.get("result", d)
        print("normalize:", d["brand_en"], d["standardized_en_title"], d["bonus_items"])
        r = await c.call_tool("normalize_kcommerce_batch", {"items": ["아누아 어성초 토너 250ml 2+1", "메디힐 티트리 마스크팩 10매입"]})
        d = r.structured_content; d = d.get("result", d)
        print("batch count:", d["count"])
        r = await c.call_tool("compare_kcommerce_unit_prices", {"items": [
            {"title": "조선미녀 맑은쌀 선크림 50ml", "price_krw": 12000},
            {"title": "[최저가] 조선미녀 맑은쌀 선크림 50ml 2개입 + 미니 10ml", "price_krw": 15000}]})
        d = r.structured_content; d = d.get("result", d)
        print("best value:", d["best_value"]["original_title"], d["best_value"]["unit_price"])
asyncio.run(main())
PY
kill $API_PID $MCP_PID 2>/dev/null
wait 2>/dev/null
echo "smoke done"
