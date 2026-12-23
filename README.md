# K-Commerce Product Name Normalizer API & MCP

**Turn messy Korean marketplace titles into clean, structured product data — built for AI agents, global K-Beauty sellers, and sourcing teams.**

Korean e-commerce titles are full of promo noise:

> [단독기획] 라운드랩 독도 토너 500ml+200ml 증정 (1+1)

Agents and overseas sellers need to know: *Which brand? Which product? How much product do I actually get? What is the real price per 100 ml?*
This service answers all of that in one call — as a **REST API**, an **MCP tool**, an **Apify actor**, or a Python library.

> Privacy & compliance: the service only processes titles and prices **you** send. It does not scrape any marketplace, store personal data, or call external services.

## What you get (structured JSON)

| Field | Description |
|---|---|
| brand_ko, brand_en | Brand from a curated dictionary of 100+ popular K-Beauty & Korean consumer brands (KO + EN spellings) |
| clean_product_name_ko | Title without promo brackets, brand, volumes, pack counts and freebie text |
| standardized_en_title | Clean English SEO title, e.g. "Round Lab Dokdo Toner 500ml" |
| promo_tags | 단독기획, 1+1, 2+1, 리필기획, 증정, 대용량, 최저가, 올리브영 어워즈, 한정기획 … |
| main_volume | {value, unit} with unit in ml / g / ea / 매 / 정 / 포 (L→ml, kg→g normalized) |
| pack_count | Main units (2개입, 50ml x 2, 1+1 without separate freebie, 더블기획) |
| bonus_items | Refills / minis / samples / gifts with volume, count and type (refill, mini, sample, gift) |
| total_volume_ml_or_g | Main × pack + bonus volumes |
| unit_price_per_100 | KRW per 100 ml/100 g, **main_only** and **including_bonus** |
| category_guess | toner, sunscreen, serum, cream, mask_pack, cleanser, supplement, other |

### Example

~~~bash
curl -X POST https://YOUR-HOST/v1/normalize \
  -H "Content-Type: application/json" -H "X-API-Key: YOUR_LICENSE_KEY" \
  -d '{"title":"[단독기획] 라운드랩 독도 토너 500ml+200ml 증정 (1+1)","price_krw":18000}'
~~~

~~~json
{
  "brand_ko": "라운드랩",
  "brand_en": "Round Lab",
  "clean_product_name_ko": "독도 토너",
  "standardized_en_title": "Round Lab Dokdo Toner 500ml",
  "promo_tags": ["1+1", "단독기획", "증정"],
  "main_volume": {"value": 500, "unit": "ml"},
  "pack_count": 1,
  "bonus_items": [{"label": "200ml 증정", "type": "gift", "volume": {"value": 200, "unit": "ml"}, "count": 1}],
  "total_volume_ml_or_g": 700,
  "unit_price_per_100": {"currency": "KRW", "basis": "per_100ml", "main_only": 3600.0, "including_bonus": 2571.43},
  "category_guess": "toner"
}
~~~

## Use cases

- **AI shopping / sourcing agents**: compare K-Beauty deals by true unit price including refills and 1+1.
- **Global sellers & cross-border marketplaces**: generate consistent English listing titles and brand names.
- **Price-intelligence & catalog teams**: deduplicate SKUs across Olive Young / Coupang / Naver style titles (from your own exported data).
- **Purchasing agents (구매대행)**: compute landed cost per 100 ml for bundles with freebies.

## API

| Method | Path | Description |
|---|---|---|
| GET | /health | Liveness, version, auth status |
| POST | /v1/normalize | {"title": str, "price_krw"?: number or "18,000원"} |
| POST | /v1/normalize/batch | {"items": [str or {title, price_krw}]}, up to **500** items |
| POST | /v1/compare | {"items": [{title, price_krw}], "include_bonus": true} → ranked by unit price |

**Auth:** set KCN_API_KEYS to a comma-separated list of license keys. Requests to /v1/* must send
X-API-Key: <key> or Authorization: Bearer <key>. If unset, auth is off (local/dev).

Polar / Creem license keys: both platforms can issue license keys as a subscription benefit.
Recommended production setup: validate keys with the provider's license validation endpoint in a small
gateway (or sync active keys into KCN_API_KEYS via webhook). The middleware here does constant-time
matching against the configured key list.

## MCP server (for AI agents)

Tools:

- normalize_kcommerce_title(title, price_krw?)
- normalize_kcommerce_batch(items) — up to 500
- compare_kcommerce_unit_prices(items, include_bonus=true)

~~~bash
python -m k_commerce_normalizer.mcp_server          # stdio (Claude Desktop, Cursor, etc.)
python -m k_commerce_normalizer.mcp_server --http   # streamable HTTP on :8765/mcp
~~~

Client config example (stdio):

~~~json
{"mcpServers": {"k-commerce-normalizer": {"command": "python", "args": ["-m", "k_commerce_normalizer.mcp_server"]}}}
~~~

## Run locally

~~~bash
pip install -r requirements.txt
python -m k_commerce_normalizer.serve                      # REST on :8000
python -m k_commerce_normalizer "토리든 다이브인 세럼 50ml 리필기획 (+50ml 리필)" 22000   # CLI
pytest -q                                                  # test suite
~~~

## Docker

~~~bash
docker build -t k-commerce-normalizer .
docker run -p 8000:8000 -e KCN_API_KEYS=your_key k-commerce-normalizer          # REST
docker run -p 8765:8765 -e MODE=mcp k-commerce-normalizer                       # MCP HTTP
~~~

## Apify

.actor/actor.json + .actor/input_schema.json are included. Input: {"items": [{"title", "price_krw"}]} or {"titles": [...]}.
Each normalized item is pushed to the default dataset (one dataset item = one billable result for pay-per-result pricing).
Suggested starting price: **$1.50 per 1,000 results**, with Apify platform usage included.

## Pricing tiers (draft — for Polar / Creem subscription checkout)

| Plan | Price | Included | Notes |
|---|---|---|---|
| Free / Trial | $0 | 200 titles / month | Try via API key, rate-limited |
| Starter | $9 / month | 10,000 titles / month | REST + MCP, batch up to 500 |
| Pro | $29 / month | 100,000 titles / month | + /v1/compare, priority support |
| Business | $99 / month | 1,000,000 titles / month | + SLA, custom brand dictionary |

Overage (draft): $1 per additional 10,000 titles. Annual billing: 2 months free.

## Limitations

- Brand detection uses a curated dictionary; unknown brands return brand_ko: null with warning brand_not_recognized.
- English titles use a product-term glossary plus Revised Romanization fallback; unusual product-line names may be romanized rather than translated.
- 1+1 is interpreted as 2 main units only when no separate freebie/bonus is listed; otherwise it is kept as a promo tag.
- Samples listed as "견본 3종" have no volume, so they are not added to total volume.

## Project layout

~~~
k_commerce_normalizer/
  engine.py        core normalizer (normalize, normalize_batch, compare_unit_prices)
  brands.py        curated brand dictionary
  romanize.py      glossary + romanization for English titles
  api.py           FastAPI app
  mcp_server.py    MCP server (stdio / streamable HTTP)
  apify_main.py    Apify actor entrypoint
tests/             pytest suite (110+ realistic cases + API/MCP tests)
.actor/            Apify actor config
Dockerfile
~~~

<!-- gumroad-store-links -->
## Related kits on Gumroad / 관련 Gumroad 키트

- **The 2026 AI Agent Economy Playbook** ($19): monetization, distribution, and agent customers — [apricotgeranium.gumroad.com/l/wtrmjv](https://apricotgeranium.gumroad.com/l/wtrmjv)
- **All products / 전체 상품**: [apricotgeranium.gumroad.com](https://apricotgeranium.gumroad.com)
