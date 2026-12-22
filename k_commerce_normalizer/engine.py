"""Core normalizer for messy Korean e-commerce product titles.

Only processes user-supplied text (+ optional KRW price). No network access, no scraping.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any, Iterable

from .brands import BRAND_INDEX
from .romanize import UNIT_EN, translate_to_en

MAX_BATCH_SIZE = 500
MAX_TITLE_LEN = 500

# ---------------------------------------------------------------- regexes
_UNIT = r"(?:ml|mL|ML|㎖|cc|CC|l|L|ℓ|g|G|kg|KG|mg|매입|매|정|캡슐|포|개입|개|입|ea|EA|Ea|pads?|Pads?|장|병|팩)"
_NUM = r"\d+(?:[.,]\d+)?"
VOL_RE = re.compile(rf"(?<![\d.])(?P<num>{_NUM})\s*(?P<unit>{_UNIT})(?![a-zA-Z가-힣])")
COUNT_UNITS = {"개입", "개", "입", "병", "팩", "ea"}
BRACKET_RE = re.compile(r"\[([^\]]*)\]|【([^】]*)】|\(([^)]*)\)|（([^）]*)）|<([^>]*)>")
MULT_AFTER_RE = re.compile(r"^\s*[xX×*]\s*(\d+)")
MULT_BEFORE_RE = re.compile(r"(\d+)\s*[xX×*]\s*$")
PROMO_MULTI_RE = re.compile(r"(?<!\d)([1-9])\s*\+\s*([1-9])(?!\d)")
JONG_RE = re.compile(r"(\d+)\s*종")
BONUS_WORDS = ["증정", "리필", "미니", "견본", "사은품", "샘플", "추가", "덤", "파우치", "키트", "여행용"]

PROMO_PATTERNS: list[tuple[str, str]] = [
    ("올리브영 어워즈", r"올리브영\s*어워즈|올영\s*어워즈"),
    ("단독기획", r"단독\s*기획|단독"),
    ("리필기획", r"리필\s*기획"),
    ("한정기획", r"한정\s*기획|한정판|한정\s*수량|한정"),
    ("더블기획", r"더블\s*기획|더블"),
    ("기획세트", r"기획\s*세트|기획세트"),
    ("기획", r"기획"),
    ("최저가", r"최저가"),
    ("증정", r"증정|사은품"),
    ("대용량", r"대용량"),
    ("특가", r"특가|할인"),
    ("리뉴얼", r"리뉴얼|renewal"),
    ("신제품", r"신제품|신상|\bNEW\b"),
    ("베스트", r"베스트|BEST|best"),
    ("본품", r"본품"),
    ("세트", r"세트|set"),
    ("올영픽", r"올영\s*픽"),
    ("공식", r"공식"),
]

CATEGORY_RULES: list[tuple[str, str]] = [
    ("sunscreen", r"선크림|선스크린|선스틱|선세럼|선쿠션|선젤|선로션|자외선\s*차단|썬크림|마일드\s*업\s*선|sunscreen|sun\s*cream"),
    ("mask_pack", r"마스크팩|시트\s*마스크|마스크|모델링팩|팩\b|sheet\s*mask|mask"),
    ("cleanser", r"클렌징|클렌저|세안|폼클렌징|cleansing|cleanser|스크럽|필링젤"),
    ("toner", r"토너|스킨토너|toner"),
    ("serum", r"세럼|앰플|에센스|serum|ampoule|essence"),
    ("cream", r"크림|로션|에멀전|에멀젼|cream|lotion|모이스처라이저|밤\b"),
    ("supplement", r"영양제|비타민|유산균|콜라겐정|오메가|홍삼|프로바이오틱|건강기능|supplement|락토핏|\d+\s*(?:정|캡슐|포)(?![가-힣])"),
]


class NormalizerError(ValueError):
    pass


def _to_float(s: str) -> float:
    return float(s.replace(",", "."))


def _num_out(v: float) -> float | int:
    return int(v) if float(v).is_integer() else round(v, 3)


def _norm_unit(unit: str, value: float) -> tuple[float, str]:
    u = unit.lower()
    if u in {"ml", "㎖", "cc"}:
        return value, "ml"
    if u in {"l", "ℓ"}:
        return value * 1000, "ml"
    if u == "g":
        return value, "g"
    if u == "kg":
        return value * 1000, "g"
    if u == "mg":
        return value / 1000, "g"
    if u in {"매", "매입", "장", "pad", "pads"}:
        return value, "매"
    if u in {"정", "캡슐"}:
        return value, "정"
    if u == "포":
        return value, "포"
    return value, "ea"


def _clean_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def _preprocess(title: str) -> str:
    t = unicodedata.normalize("NFKC", title)
    t = t.replace("＋", "+").replace("ㅣ", "|")
    return _clean_ws(t)


# ---------------------------------------------------------------- brand
def _find_brand(text: str) -> tuple[str | None, str | None, tuple[int, int] | None]:
    low = text.lower()
    best = None  # (pos, -len, ko, en, end)
    for key, ko, en in BRAND_INDEX:
        start = 0
        while True:
            pos = low.find(key, start)
            if pos < 0:
                break
            end = pos + len(key)
            ok = True
            if key.isascii():
                before = low[pos - 1] if pos > 0 else " "
                after = low[end] if end < len(low) else " "
                ok = not (before.isalnum() or after.isalnum())
            if len(key) <= 1:
                before = text[pos - 1] if pos > 0 else " "
                after = text[end] if end < len(text) else " "
                ok = ok and not ("가" <= before <= "힣") and not ("가" <= after <= "힣")
            if ok:
                cand = (pos, -len(key), ko, en, end)
                if best is None or cand[:2] < best[:2]:
                    best = cand
                break
            start = pos + 1
    if best is None:
        return None, None, None
    return best[2], best[3], (best[0], best[4])


# ---------------------------------------------------------------- promos
def _promo_tags(text: str) -> list[str]:
    tags: list[str] = []
    for m in PROMO_MULTI_RE.finditer(text):
        tags.append(f"{m.group(1)}+{m.group(2)}")
    for label, pat in PROMO_PATTERNS:
        if re.search(pat, text, re.I):
            tags.append(label)
    # collapse redundant "기획" if a more specific *기획 exists
    if "기획" in tags and any(t in tags for t in ("단독기획", "리필기획", "한정기획", "더블기획", "기획세트")):
        tags.remove("기획")
    if "한정기획" in tags and "한정" in tags:
        tags.remove("한정")
    out: list[str] = []
    for t in tags:
        if t not in out:
            out.append(t)
    return out


# ---------------------------------------------------------------- volumes
def _volumes(text: str) -> list[dict[str, Any]]:
    vols = []
    for m in VOL_RE.finditer(text):
        raw_unit = m.group("unit")
        val, unit = _norm_unit(raw_unit, _to_float(m.group("num")))
        # multiplier like "50ml x 2" or "2 x 50ml"
        mult = 1
        ma = MULT_AFTER_RE.match(text[m.end():])
        mb = MULT_BEFORE_RE.search(text[: m.start()])
        if ma:
            mult = int(ma.group(1))
        elif mb:
            mult = int(mb.group(1))
        vols.append({
            "start": m.start(), "end": m.end(), "value": val, "unit": unit,
            "raw_unit": raw_unit.lower(), "mult": mult, "text": m.group(0),
        })
    return vols


def _split_plus(text: str) -> list[tuple[int, str]]:
    """Split on '+' that separates items (not part of '1+1')."""
    parts: list[tuple[int, str]] = []
    last = 0
    for m in re.finditer(r"\+", text):
        i = m.start()
        prev = text[i - 1] if i > 0 else ""
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if prev.isdigit() and nxt.isdigit():
            continue
        parts.append((last, text[last:i]))
        last = i + 1
    parts.append((last, text[last:]))
    return parts


def _category(text: str) -> str:
    for cat, pat in CATEGORY_RULES:
        if re.search(pat, text, re.I):
            return cat
    return "other"


def _bonus_type(seg: str) -> str:
    if "리필" in seg:
        return "refill"
    if "미니" in seg or "여행용" in seg:
        return "mini"
    if "견본" in seg or "샘플" in seg:
        return "sample"
    return "gift"


def _bracket_label(v: dict, bracket_spans: list, flat_text: str) -> str:
    for bs, be, content in bracket_spans:
        if bs < v["start"] < be:
            return _clean_ws(content.replace("+", " "))
    return _clean_ws(v["text"] + " " + flat_text[v["end"]: v["end"] + 4])


def _label(seg: str) -> str:
    s = BRACKET_RE.sub(lambda m: " " + next(g for g in m.groups() if g is not None) + " ", seg)
    s = re.sub(r"[\[\]()（）【】]", " ", s)
    s = PROMO_MULTI_RE.sub(" ", s)
    return _clean_ws(s)


# ---------------------------------------------------------------- main
def normalize(title: str, price_krw: float | int | str | None = None) -> dict[str, Any]:
    if not isinstance(title, str):
        raise NormalizerError("title must be a string")
    if len(title) > MAX_TITLE_LEN:
        raise NormalizerError(f"title too long (max {MAX_TITLE_LEN} chars)")
    price = _parse_price(price_krw)
    original = title
    text = _preprocess(title)
    warnings: list[str] = []

    promo_tags = _promo_tags(text)
    brand_ko, brand_en, brand_span = _find_brand(text)

    # Work on a copy where brackets are flattened to spaces (content kept) so positions map 1:1.
    flat = list(text)
    bracket_spans: list[tuple[int, int, str]] = []
    for m in BRACKET_RE.finditer(text):
        content = next(g for g in m.groups() if g is not None)
        bracket_spans.append((m.start(), m.end(), content))
        flat[m.start()] = " "
        flat[m.end() - 1] = " "
    flat_text = "".join(flat)

    vols = _volumes(flat_text)
    segments = _split_plus(flat_text)

    def seg_index(pos: int) -> int:
        idx = 0
        for i, (s, seg) in enumerate(segments):
            if s <= pos < s + len(seg) + 1:
                idx = i
        return idx

    main_vols: list[dict[str, Any]] = []
    bonus_vols: list[dict[str, Any]] = []
    bonus_items: list[dict[str, Any]] = []

    # First pass: classify each volume.
    for v in vols:
        si = seg_index(v["start"])
        seg_start, seg = segments[si]
        v["seg"] = si
        is_bonus = False
        if si > 0:
            is_bonus = True
        else:
            # within main segment: volume followed by bonus word before next volume / end
            after = flat_text[v["end"]: v["end"] + 8]
            before = flat_text[max(seg_start, v["start"] - 6): v["start"]]
            if re.match(r"\s*(?:x\s*\d+\s*)?(?:증정|리필용|리필\b|미니|견본|사은품|샘플)", after) and not re.search(r"리필\s*기획", after):
                is_bonus = True
            elif re.search(r"(미니|견본|샘플|사은품)\s*$", before):
                is_bonus = True
            # inside a bracket that is a bonus bracket, e.g. "(+50ml 리필)" -> handled by '+' split? "(+50ml" has plus
        if v["unit"] == "ea" and v["raw_unit"] in COUNT_UNITS and si == 0:
            # a count like "2개입" — pack count, not a volume unless nothing else
            v["is_count"] = True
        else:
            v["is_count"] = False
        (bonus_vols if is_bonus else main_vols).append(v)

    # If the very first volume was classified bonus because of wording but no other main volume exists,
    # treat it as main (e.g. "토너 리필 500ml" is a refill product itself).
    real_main = [v for v in main_vols if not v["is_count"]]
    if not real_main and bonus_vols:
        first = bonus_vols[0]
        if first["seg"] == 0:
            bonus_vols.remove(first)
            main_vols.append(first)
            real_main = [first]

    real_main.sort(key=lambda v: v["start"])
    main = real_main[0] if real_main else None

    # pack count
    pack_count = 1
    pack_source = None
    counts_in_main = [v for v in main_vols if v["is_count"]]
    if main and main["mult"] > 1:
        pack_count, pack_source = main["mult"], "multiplier"
    elif counts_in_main:
        pack_count, pack_source = int(counts_in_main[0]["value"]), "count"
    elif main is None and counts_in_main:
        pass

    # If no volume but count like "마스크 10개" — use count as main volume ea
    if main is None and counts_in_main:
        c = counts_in_main[0]
        main = {**c, "unit": "ea"}
        pack_count = 1

    multi = PROMO_MULTI_RE.search(text)
    bonus_plus_segments = [(s, seg) for s, seg in segments[1:] if seg.strip()]
    if multi and pack_source is None:
        a, b = int(multi.group(1)), int(multi.group(2))
        has_bonus_content = bool(bonus_vols) or any(
            any(w in seg for w in BONUS_WORDS) or JONG_RE.search(seg) for _, seg in bonus_plus_segments
        ) or any(any(w in c for w in ("리필", "미니", "견본", "샘플")) for *_, c in bracket_spans)
        if a == 1 and b == 1:
            if not has_bonus_content:
                pack_count, pack_source = 2, "1+1"
        else:
            pack_count, pack_source = a, f"{a}+{b}"
            if main is not None and not has_bonus_content:
                bonus_items.append({
                    "label": f"{b}개 추가 증정 ({a}+{b})", "type": "gift",
                    "volume": {"value": _num_out(main["value"]), "unit": main["unit"]}, "count": b,
                })
            elif main is not None and has_bonus_content:
                pack_count = a

    # "더블기획" without explicit count => 2
    if "더블기획" in promo_tags and pack_source is None and not bonus_vols and main is not None:
        pack_count, pack_source = 2, "더블기획"

    # bonus volumes -> bonus items
    for v in bonus_vols:
        seg_start, seg = segments[v["seg"]]
        cnt = v["mult"] if v["mult"] > 1 else 1
        seg_counts = [x for x in vols if x["seg"] == v["seg"] and x["unit"] == "ea" and x["raw_unit"] in COUNT_UNITS and x is not v]
        if seg_counts and v["mult"] == 1:
            cnt = int(seg_counts[0]["value"])
        if v["unit"] == "ea" and v["raw_unit"] in COUNT_UNITS and v["seg"] > 0:
            # "+ 2개" bonus count of main
            bonus_items.append({
                "label": _label(seg), "type": _bonus_type(seg),
                "volume": {"value": _num_out(main["value"]), "unit": main["unit"]} if main else None,
                "count": int(v["value"]),
            })
            continue
        bonus_items.append({
            "label": _label(seg) if v["seg"] > 0 else _bracket_label(v, bracket_spans, flat_text),
            "type": _bonus_type(seg if v["seg"] > 0 else flat_text[v["start"]: v["end"] + 8]),
            "volume": {"value": _num_out(v["value"]), "unit": v["unit"]},
            "count": cnt,
        })

    # bonus segments without volumes (e.g. "+ 견본 3종", "+ 키링", "+ 2매")
    for i, (s, seg) in enumerate(segments[1:], start=1):
        if not seg.strip():
            continue
        if any(v["seg"] == i for v in bonus_vols):
            continue
        jong = JONG_RE.search(seg)
        cnt_m = re.search(r"(\d+)\s*(?:개|매|종)", seg)
        cnt = int(cnt_m.group(1)) if cnt_m else (int(jong.group(1)) if jong else 1)
        bonus_items.append({
            "label": _label(seg), "type": _bonus_type(seg), "volume": None, "count": cnt,
        })

    # bonus volumes inside brackets without "+" e.g. "(미니 10ml 증정)"
    for v in bonus_vols:
        if v["seg"] == 0 and any(bs < v["start"] < be and "+" not in c for bs, be, c in bracket_spans):
            if not any(b["volume"] and b["volume"]["value"] == _num_out(v["value"]) for b in bonus_items):
                c = next(c for bs, be, c in bracket_spans if bs < v["start"] < be)
                bonus_items.append({"label": _clean_ws(c), "type": _bonus_type(c),
                                    "volume": {"value": _num_out(v["value"]), "unit": v["unit"]},
                                    "count": v["mult"] if v["mult"] > 1 else 1})
    # bracket bonus without plus, e.g. "(미니 10ml 증정)" — covered if volume inside bracket classified?
    # brackets are flattened, so volumes inside brackets are found. A bracket volume not after '+' in main segment:
    for bs, be, content in bracket_spans:
        if "+" in content or PROMO_MULTI_RE.fullmatch(content.strip()):
            continue
        if any(w in content for w in ("증정", "사은품", "견본", "샘플")) and not any(bs <= v["start"] < be for v in vols) \
                and not any(content.strip() == b["label"] for b in bonus_items):
            jong = JONG_RE.search(content)
            bonus_items.append({"label": _clean_ws(content), "type": _bonus_type(content), "volume": None,
                                "count": int(jong.group(1)) if jong else 1})

    # volumes
    main_volume = {"value": _num_out(main["value"]), "unit": main["unit"]} if main else None

    def vol_ml_g(vol: dict | None, cnt: int = 1) -> float | None:
        if not vol or vol["unit"] not in ("ml", "g"):
            return None
        return float(vol["value"]) * cnt

    total_main = None
    total_all = None
    total_unit = None
    if main:
        if main["unit"] in ("ml", "g"):
            total_unit = main["unit"]
            total_main = main["value"] * pack_count
            total_all = total_main
            for b in bonus_items:
                bv = vol_ml_g(b["volume"], b["count"])
                if bv is not None:
                    total_all += bv
        else:
            total_unit = main["unit"]
            total_main = main["value"] * pack_count
            total_all = total_main
            for b in bonus_items:
                if b["volume"] and b["volume"]["unit"] == main["unit"]:
                    total_all += float(b["volume"]["value"]) * b["count"]

    unit_price = None
    if price is not None:
        unit_price = {"currency": "KRW", "basis": None, "main_only": None, "including_bonus": None}
        if main and main["unit"] in ("ml", "g") and total_main:
            unit_price["basis"] = "per_100" + main["unit"]
            unit_price["main_only"] = round(price / total_main * 100, 2)
            unit_price["including_bonus"] = round(price / total_all * 100, 2) if total_all else None
        elif main and main["unit"] in ("매", "정", "포", "ea") and total_main:
            unit_price["basis"] = "per_1" + main["unit"]
            unit_price["main_only"] = round(price / total_main, 2)
            unit_price["including_bonus"] = round(price / total_all, 2) if total_all else None

    # clean product name
    name = flat_text
    if brand_span:
        name = name[: brand_span[0]] + " " + name[brand_span[1]:]
    # remove bonus segments (after first '+')
    segs_name = _split_plus(name)
    name = segs_name[0][1]
    # drop bracket contents that describe bonuses, e.g. "(미니 10ml 증정)"
    bonus_brackets = [c for bs, be, c in bracket_spans
                      if any(w in c for w in ("증정", "사은품", "견본", "샘플", "리필", "미니")) and "리필기획" not in c]
    for c in bonus_brackets:
        name = name.replace(c, " ")
    # remove bonus text in main segment after a bonus-marked volume
    name = VOL_RE.sub(" ", name)
    name = re.sub(r"(?<![\d])\d+\s*(?:개입|개|입|병|팩)(?![a-zA-Z가-힣])", " ", name)
    name = PROMO_MULTI_RE.sub(" ", name)
    name = re.sub(r"[xX×*]\s*\d+", " ", name)
    for label, pat in PROMO_PATTERNS:
        name = re.sub(pat, " ", name, flags=re.I)
    name = re.sub(r"무료\s*배송|오늘\s*출발|당일\s*배송|로켓\s*배송|정품|공식몰|해외\s*직구", " ", name)
    name = re.sub(r"증정|사은품|견본|리필|최저가|단독", " ", name)
    name = re.sub(r"[\[\]()（）【】<>|/,_~!★☆♥♡·•]+", " ", name)
    name = re.sub(r"(?<!\w)[+\-]+(?!\w)", " ", name)
    name = _clean_ws(name)
    name = re.sub(r"\s*\+\s*$", "", name).strip(" +-")

    en_name = translate_to_en(name)
    title_parts = [p for p in [brand_en, en_name] if p]
    std_en = " ".join(title_parts)
    if main:
        std_en += f" {main_volume['value']}{UNIT_EN.get(main_volume['unit'], main_volume['unit'])}"
    if pack_count > 1:
        std_en += f" x {pack_count}"
    std_en = _clean_ws(std_en)

    if brand_ko is None:
        warnings.append("brand_not_recognized")
    if main is None:
        warnings.append("volume_not_found")

    return {
        "original_title": original,
        "price_krw": _num_out(price) if price is not None else None,
        "brand_ko": brand_ko,
        "brand_en": brand_en,
        "clean_product_name_ko": name,
        "standardized_en_title": std_en,
        "promo_tags": promo_tags,
        "main_volume": main_volume,
        "pack_count": pack_count,
        "bonus_items": bonus_items,
        "total_volume_ml_or_g": _num_out(total_all) if total_all is not None else None,
        "total_main_volume": _num_out(total_main) if total_main is not None else None,
        "total_volume_unit": total_unit,
        "unit_price_per_100": unit_price,
        "category_guess": _category(text),
        "warnings": warnings,
    }


def _parse_price(p: Any) -> float | None:
    if p is None or p == "":
        return None
    if isinstance(p, bool):
        raise NormalizerError("price_krw must be a number")
    if isinstance(p, (int, float)):
        v = float(p)
    elif isinstance(p, str):
        s = re.sub(r"[^\d.]", "", unicodedata.normalize("NFKC", p))
        if not s:
            return None
        v = float(s)
    else:
        raise NormalizerError("price_krw must be a number")
    if v < 0:
        raise NormalizerError("price_krw must be >= 0")
    return v


def _item_fields(item: Any) -> tuple[str, Any]:
    if isinstance(item, str):
        return item, None
    if isinstance(item, dict):
        title = item.get("title")
        if title is None:
            raise NormalizerError("each item needs a 'title'")
        return title, item.get("price_krw", item.get("price"))
    # pydantic-like
    if hasattr(item, "title"):
        return item.title, getattr(item, "price_krw", None)
    raise NormalizerError("item must be a string or {title, price_krw}")


def normalize_batch(items: Iterable[Any]) -> list[dict[str, Any]]:
    items = list(items)
    if len(items) > MAX_BATCH_SIZE:
        raise NormalizerError(f"batch too large: {len(items)} > {MAX_BATCH_SIZE}")
    out = []
    for i, it in enumerate(items):
        try:
            t, p = _item_fields(it)
            r = normalize(t, p)
            r["index"] = i
            out.append(r)
        except NormalizerError as e:
            out.append({"index": i, "error": str(e)})
    return out


def compare_unit_prices(items: Iterable[Any], include_bonus: bool = True) -> dict[str, Any]:
    """Normalize items and rank by unit price (cheapest per 100ml/100g first)."""
    results = normalize_batch(items)
    key = "including_bonus" if include_bonus else "main_only"
    ranked, unranked = [], []
    for r in results:
        up = r.get("unit_price_per_100") if "error" not in r else None
        if up and up.get(key) is not None:
            ranked.append({
                "index": r["index"], "original_title": r["original_title"], "brand_en": r["brand_en"],
                "price_krw": r["price_krw"], "basis": up["basis"], "unit_price": up[key],
                "unit_price_main_only": up["main_only"], "unit_price_including_bonus": up["including_bonus"],
                "total_volume": r["total_volume_ml_or_g"], "total_volume_unit": r["total_volume_unit"],
            })
        else:
            unranked.append({"index": r.get("index"), "original_title": r.get("original_title"),
                             "reason": r.get("error") or ("missing_price" if r.get("price_krw") is None else "no_comparable_volume")})
    ranked.sort(key=lambda x: x["unit_price"])
    for i, r in enumerate(ranked, start=1):
        r["rank"] = i
    return {"ranked": ranked, "unranked": unranked, "best_value": ranked[0] if ranked else None,
            "compared_on": key}
