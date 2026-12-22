import pytest

from k_commerce_normalizer import normalize
from cases import CASES

IDS = [c[0][:40] or "<empty>" for c in CASES]


@pytest.mark.parametrize("title,price,exp", CASES, ids=IDS)
def test_case(title, price, exp):
    r = normalize(title, price)
    if "brand_ko" in exp:
        assert r["brand_ko"] == exp["brand_ko"]
    if "brand_en" in exp:
        assert r["brand_en"] == exp["brand_en"]
    if "name" in exp:
        assert r["clean_product_name_ko"] == exp["name"]
    if "main" in exp:
        if exp["main"] is None:
            assert r["main_volume"] is None
        else:
            assert r["main_volume"] == {"value": exp["main"][0], "unit": exp["main"][1]}
    if "pack" in exp:
        assert r["pack_count"] == exp["pack"]
    if "bonus_count" in exp:
        assert len(r["bonus_items"]) == exp["bonus_count"]
    if "bonus_vols" in exp:
        got = [(b["volume"]["value"], b["volume"]["unit"]) for b in r["bonus_items"] if b["volume"]]
        assert got == [tuple(x) for x in exp["bonus_vols"]]
    if "total" in exp:
        assert r["total_volume_ml_or_g"] == exp["total"]
    if "category" in exp:
        assert r["category_guess"] == exp["category"]
    for t in exp.get("tags", []):
        assert t in r["promo_tags"], r["promo_tags"]
    if "unit_main" in exp:
        assert r["unit_price_per_100"]["main_only"] == pytest.approx(exp["unit_main"])
    if "unit_bonus" in exp:
        assert r["unit_price_per_100"]["including_bonus"] == pytest.approx(exp["unit_bonus"])
    # invariants
    assert r["original_title"] == title
    assert isinstance(r["promo_tags"], list) and isinstance(r["bonus_items"], list)
    assert r["pack_count"] >= 1
    assert r["standardized_en_title"] is not None
    if r["total_volume_ml_or_g"] is not None and r["total_main_volume"] is not None:
        assert r["total_volume_ml_or_g"] >= r["total_main_volume"]
