"""Revised Romanization of Korean (basic, no assimilation) + product-term glossary."""
from __future__ import annotations

import re

_INITIALS = ["g", "kk", "n", "d", "tt", "r", "m", "b", "pp", "s", "ss", "", "j", "jj", "ch", "k", "t", "p", "h"]
_MEDIALS = ["a", "ae", "ya", "yae", "eo", "e", "yeo", "ye", "o", "wa", "wae", "oe", "yo",
            "u", "wo", "we", "wi", "yu", "eu", "ui", "i"]
_FINALS = ["", "k", "k", "k", "n", "n", "n", "t", "l", "k", "m", "l", "l", "l", "p", "l",
           "m", "p", "p", "t", "t", "ng", "t", "t", "k", "t", "p", "t"]

# Glossary: Korean product words / product-line names -> English (longest match first).
GLOSSARY: dict[str, str] = {
    "윤조에센스": "First Care Activating Serum",
    "자작나무": "Birch Juice",
    "어성초": "Heartleaf",
    "약산성": "Mildly Acidic",
    "히알루론산": "Hyaluronic Acid",
    "나이아신아마이드": "Niacinamide",
    "프로바이오틱스": "Probiotics",
    "히알루론": "Hyaluronic",
    "세라마이드": "Ceramide",
    "판테놀": "Panthenol",
    "콜라겐": "Collagen",
    "레티놀": "Retinol",
    "비타민": "Vitamin",
    "시카": "Cica",
    "다이브인": "Dive-In",
    "맑은쌀": "Rice",
    "독도": "Dokdo",
    "자작": "Birch",
    "수분": "Moisture",
    "진정": "Soothing",
    "저자극": "Low Irritant",
    "브라이트닝": "Brightening",
    "미백": "Brightening",
    "주름": "Wrinkle",
    "탄력": "Firming",
    "모공": "Pore",
    "각질": "Exfoliating",
    "트러블": "Trouble Care",
    "그린티": "Green Tea",
    "티트리": "Tea Tree",
    "그린": "Green",
    "업": "Up",
    "리들샷": "Reedle Shot",
    "마일드업선": "Mild Up Sun",
    "녹차": "Green Tea",
    "저분자": "Low Molecular",
    "결광": "Radiance",
    "스네일": "Snail",
    "뮤신": "Mucin",
    "펩타이드": "Peptide",
    "핑크": "Pink",
    "청귤": "Green Tangerine",
    "비타": "Vita",
    "비피다": "Bifida",
    "아토베리어": "Atobarrier",
    "워터풀": "Waterfull",
    "워터뱅크": "Water Bank",
    "레드": "Red",
    "블레미쉬": "Blemish",
    "클리어": "Clear",
    "익스트림": "Extreme",
    "하이드로": "Hydro",
    "리플렉팅": "Reflecting",
    "에센셜": "Essential",
    "마데카소사이드": "Madecassoside",
    "센텔라": "Centella",
    "마다가스카르": "Madagascar",
    "토닝": "Toning",
    "퓨어": "Pure",
    "녹두": "Mung Bean",
    "화산송이": "Volcanic",
    "굿모닝": "Good Morning",
    "골드": "Gold",
    "생유산균": "Probiotics",
    "쥬시": "Juicy",
    "래스팅": "Lasting",
    "킬커버": "Kill Cover",
    "립앤치크": "Lip & Cheek",
    "블러리": "Blurry",
    "푸딩팟": "Pudding Pot",
    "섀도우": "Shadow",
    "팔레트": "Palette",
    "잉크": "Ink",
    "무드": "Mood",
    "글로이": "Glowy",
    "벨벳": "Velvet",
    "립": "Lip",
    "퍼펙트": "Perfect",
    "자음생": "Timetreasure",
    "슬리핑": "Sleeping",
    "신라면": "Shin Ramyun",
    "진라면": "Jin Ramyun",
    "매운맛": "Spicy",
    "왕교자": "King Dumplings",
    "백미": "White Rice",
    "불닭볶음면": "Buldak Bokkeum Myeon",
    "콩": "Soybean",
    "모이스처": "Moisture",
    "모이스쳐": "Moisture",
    "실키": "Silky",
    "데일리": "Daily",
    "유브이": "UV",
    "바이오": "Bio",
    "딥": "Deep",
    "클린": "Clean",
    "선": "Sun",
    "병풀": "Cica",
    "쌀": "Rice",
    "꿀": "Honey",
    "무기자차": "Mineral",
    "클렌징오일": "Cleansing Oil",
    "클렌징폼": "Cleansing Foam",
    "클렌징밤": "Cleansing Balm",
    "클렌징워터": "Cleansing Water",
    "클렌징": "Cleansing",
    "클렌저": "Cleanser",
    "선크림": "Sunscreen",
    "선스크린": "Sunscreen",
    "선스틱": "Sun Stick",
    "선세럼": "Sun Serum",
    "선쿠션": "Sun Cushion",
    "선젤": "Sun Gel",
    "토너패드": "Toner Pad",
    "토너": "Toner",
    "세럼": "Serum",
    "앰플": "Ampoule",
    "에센스": "Essence",
    "아이크림": "Eye Cream",
    "핸드크림": "Hand Cream",
    "수분크림": "Moisturizing Cream",
    "크림": "Cream",
    "에멀젼": "Emulsion",
    "에멀전": "Emulsion",
    "로션": "Lotion",
    "마스크팩": "Sheet Mask",
    "마스크": "Mask",
    "시트팩": "Sheet Mask",
    "패드": "Pad",
    "미스트": "Mist",
    "오일": "Oil",
    "밤": "Balm",
    "젤": "Gel",
    "쿠션": "Cushion",
    "파운데이션": "Foundation",
    "립밤": "Lip Balm",
    "립틴트": "Lip Tint",
    "틴트": "Tint",
    "립스틱": "Lipstick",
    "샴푸": "Shampoo",
    "트리트먼트": "Treatment",
    "컨디셔너": "Conditioner",
    "바디워시": "Body Wash",
    "바디로션": "Body Lotion",
    "바디크림": "Body Cream",
    "올인원": "All In One",
    "영양제": "Supplement",
    "유산균": "Probiotics",
    "오메가": "Omega",
    "홍삼": "Red Ginseng",
    "멀티비타민": "Multivitamin",
    "리필": "Refill",
    "기획": "Set",
    "세트": "Set",
    "더블": "Double",
    "대용량": "Large Size",
    "미니": "Mini",
    "포맨": "For Men",
    "맨": "Men",
    "키즈": "Kids",
    "베이비": "Baby",
    "마일드": "Mild",
    "오리지널": "Original",
    "오리지날": "Original",
    "인텐시브": "Intensive",
    "하이드레이팅": "Hydrating",
    "수딩": "Soothing",
    "카밍": "Calming",
    "글로우": "Glow",
    "워터": "Water",
    "폼": "Foam",
    "스틱": "Stick",
    "팩": "Pack",
    "스킨": "Skin",
    "솔루션": "Solution",
    "케어": "Care",
    "리페어": "Repair",
    "베리어": "Barrier",
    "배리어": "Barrier",
    "포어": "Pore",
    "블랙헤드": "Blackhead",
    "필링": "Peeling",
    "스크럽": "Scrub",
    "솝": "Soap",
    "비누": "Soap",
    "치약": "Toothpaste",
    "세대": "Generation",
    "매트": "Matte",
    "톤업": "Tone Up",
    "톤보정": "Tone Correcting",
}
_GLOSSARY_KEYS = sorted(GLOSSARY, key=len, reverse=True)
_HANGUL = re.compile(r"[가-힣]+")


def romanize_word(word: str) -> str:
    out = []
    for ch in word:
        code = ord(ch) - 0xAC00
        if 0 <= code < 11172:
            i, m, f = code // 588, (code % 588) // 28, code % 28
            out.append(_INITIALS[i] + _MEDIALS[m] + _FINALS[f])
        else:
            out.append(ch)
    s = "".join(out)
    return s[:1].upper() + s[1:]


UNIT_EN = {"매": " sheets", "정": " tablets", "포": " sachets", "ea": " ea"}


def translate_to_en(text: str) -> str:
    """Translate known product terms, romanize remaining Hangul."""
    if not text:
        return ""
    tokens_out: list[str] = []
    for token in text.split():
        # apply glossary within token (handles compounds like '독도토너')
        pieces: list[str] = []
        rest = token
        while rest:
            hit = None
            for k in _GLOSSARY_KEYS:
                if rest.startswith(k):
                    hit = k
                    break
            if hit:
                pieces.append(GLOSSARY[hit])
                rest = rest[len(hit):]
                continue
            m = _HANGUL.match(rest)
            if m:
                # consume hangul until next glossary key start
                run = m.group(0)
                cut = len(run)
                for idx in range(1, len(run)):
                    if any(run.startswith(k, idx) for k in _GLOSSARY_KEYS):
                        cut = idx
                        break
                pieces.append(romanize_word(run[:cut]))
                rest = rest[cut:]
                continue
            # non-hangul run
            m2 = re.match(r"[^가-힣]+", rest)
            pieces.append(m2.group(0))
            rest = rest[m2.end():]
        tokens_out.append(" ".join(p for p in pieces if p))
    result = " ".join(tokens_out)
    return re.sub(r"\s+", " ", result).strip()
