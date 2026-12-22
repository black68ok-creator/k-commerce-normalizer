"""Realistic Korean K-Beauty / e-commerce title cases with expected fields.

Each case: (title, price_krw or None, expected dict). Expected keys may include:
brand_ko, brand_en, name (clean_product_name_ko), main (value, unit), pack, bonus_count,
bonus_vols (list of (value, unit) for bonus items with volume), total, category, tags (subset),
unit_main, unit_bonus.
"""

CASES = [
    # --- the four reference examples ---
    ("[단독기획] 라운드랩 독도 토너 500ml+200ml 증정 (1+1)", 18000,
     dict(brand_ko="라운드랩", brand_en="Round Lab", name="독도 토너", main=(500, "ml"), pack=1, bonus_count=1,
          bonus_vols=[(200, "ml")], total=700, category="toner", tags=["단독기획", "1+1", "증정"],
          unit_main=3600.0, unit_bonus=2571.43)),
    ("[최저가] 조선미녀 맑은쌀 선크림 50ml 2개입 + 미니 10ml", 15000,
     dict(brand_ko="조선미녀", brand_en="Beauty of Joseon", name="맑은쌀 선크림", main=(50, "ml"), pack=2, bonus_count=1,
          bonus_vols=[(10, "ml")], total=110, category="sunscreen", tags=["최저가"],
          unit_main=15000.0, unit_bonus=13636.36)),
    ("토리든 다이브인 세럼 50ml 리필기획 (+50ml 리필)", 22000,
     dict(brand_ko="토리든", brand_en="Torriden", name="다이브인 세럼", main=(50, "ml"), pack=1, bonus_count=1,
          bonus_vols=[(50, "ml")], total=100, category="serum", tags=["리필기획"],
          unit_main=44000.0, unit_bonus=22000.0)),
    ("설화수 윤조에센스 6세대 90ml 본품 + 견본 3종", 130000,
     dict(brand_ko="설화수", brand_en="Sulwhasoo", main=(90, "ml"), pack=1, bonus_count=1, total=90,
          category="serum", tags=["본품"], unit_main=144444.44, unit_bonus=144444.44)),

    # --- toners ---
    ("아누아 어성초 77 진정 토너 250ml", 19000, dict(brand_ko="아누아", main=(250, "ml"), pack=1, total=250, category="toner", unit_main=7600.0)),
    ("라운드랩 자작나무 수분 토너 300ml", None, dict(brand_ko="라운드랩", main=(300, "ml"), category="toner")),
    ("이니스프리 그린티 히알루론산 토너 170ml", 15000, dict(brand_ko="이니스프리", main=(170, "ml"), category="toner")),
    ("넘버즈인 3번 결광 토너 200ml", None, dict(brand_ko="넘버즈인", main=(200, "ml"), category="toner")),
    ("아비브 어성초 카밍 토너 스킨 부스터 200ml", None, dict(brand_ko="아비브", main=(200, "ml"), category="toner")),
    ("믹순 콩 에센스 토너 100ml", None, dict(brand_ko="믹순", category="toner")),
    ("[1+1] 라운드랩 독도 토너 500ml", 22000, dict(brand_ko="라운드랩", main=(500, "ml"), pack=2, total=1000, tags=["1+1"], unit_main=2200.0)),
    ("토리든 다이브인 저분자 히알루론산 토너 300ml 더블기획", None, dict(brand_ko="토리든", pack=2, total=600, tags=["더블기획"])),
    ("SKIN1004 마다가스카르 센텔라 토닝 토너 210ml", None, dict(brand_ko="스킨1004", brand_en="SKIN1004", main=(210, "ml"), category="toner")),
    ("구달 맑은 어성초 진정 토너 160ml", None, dict(category="toner")),

    # --- sunscreens ---
    ("조선미녀 맑은쌀 선크림 50ml", 12000, dict(brand_ko="조선미녀", main=(50, "ml"), category="sunscreen", unit_main=24000.0)),
    ("라운드랩 자작나무 수분 선크림 50ml 1+1", 18000, dict(brand_ko="라운드랩", main=(50, "ml"), pack=2, total=100, category="sunscreen", unit_main=18000.0)),
    ("달바 워터풀 톤업 선크림 50ml", None, dict(brand_ko="달바", category="sunscreen")),
    ("닥터지 그린 마일드 업 선 50ml", None, dict(brand_ko="닥터지", category="sunscreen")),
    ("아누아 어성초 실키 모이스처 선크림 50ml 2개입", None, dict(brand_ko="아누아", pack=2, total=100, category="sunscreen")),
    ("이니스프리 데일리 유브이 선크림 50ml", None, dict(brand_ko="이니스프리", category="sunscreen")),
    ("뷰티 선스틱 20g", None, dict(main=(20, "g"), category="sunscreen")),
    ("토리든 다이브인 마일드 선크림 60ml + 선크림 20ml 증정", 16000, dict(brand_ko="토리든", main=(60, "ml"), bonus_vols=[(20, "ml")], total=80, category="sunscreen", unit_bonus=20000.0)),
    ("[올리브영 어워즈] 조선미녀 맑은쌀 선크림 50ml", None, dict(brand_ko="조선미녀", tags=["올리브영 어워즈"], category="sunscreen")),
    ("스킨푸드 선크림 50ml", None, dict(brand_ko="스킨푸드", category="sunscreen")),

    # --- serums / ampoules / essences ---
    ("코스알엑스 스네일 뮤신 에센스 100ml", 17000, dict(brand_ko="코스알엑스", brand_en="COSRX", main=(100, "ml"), category="serum")),
    ("COSRX Advanced Snail 96 Mucin Essence 100ml", None, dict(brand_ko="코스알엑스", main=(100, "ml"), category="serum")),
    ("토리든 다이브인 세럼 50ml", None, dict(brand_ko="토리든", category="serum")),
    ("아누아 어성초 70 데일리 로션 세럼? 아님 앰플 30ml", None, dict(brand_ko="아누아", main=(30, "ml"), category="serum")),
    ("메디큐브 PDRN 핑크 펩타이드 앰플 30ml", None, dict(brand_ko="메디큐브", main=(30, "ml"), category="serum")),
    ("VT 리들샷 100 에센스 50ml", None, dict(brand_ko="VT", category="serum")),
    ("넘버즈인 5번 비타민 세럼 30ml", None, dict(brand_ko="넘버즈인", category="serum")),
    ("설화수 윤조에센스 90ml", None, dict(brand_ko="설화수", category="serum")),
    ("구달 청귤 비타C 세럼 30ml + 청귤 세럼 10ml 증정", 15000, dict(main=(30, "ml"), bonus_vols=[(10, "ml")], total=40, category="serum")),
    ("아이오페 레티놀 세럼 30ml", None, dict(brand_ko="아이오페", category="serum")),
    ("마녀공장 비피다 앰플 50ml", None, dict(brand_ko="마녀공장", category="serum")),
    ("에스트라 아토베리어365 세라마이드 세럼 40ml", None, dict(brand_ko="에스트라")),

    # --- creams / lotions ---
    ("에스트라 아토베리어365 크림 80ml", 28000, dict(brand_ko="에스트라", main=(80, "ml"), category="cream", unit_main=35000.0)),
    ("일리윤 세라마이드 아토 로션 350ml", None, dict(brand_ko="일리윤", main=(350, "ml"), category="cream")),
    ("라네즈 워터뱅크 크림 50ml", None, dict(brand_ko="라네즈", category="cream")),
    ("닥터지 레드 블레미쉬 클리어 수딩 크림 70ml", None, dict(brand_ko="닥터지", category="cream")),
    ("아토팜 MLE 크림 100ml", None, dict(brand_ko="아토팜", category="cream")),
    ("제로이드 인텐시브 크림 80ml", None, dict(brand_ko="제로이드", category="cream")),
    ("피지오겔 데일리 모이스쳐 크림 150ml", None, dict(brand_ko="피지오겔")),
    ("리얼베리어 익스트림 크림 50ml 2개", None, dict(brand_ko="리얼베리어", pack=2, total=100, category="cream")),
    ("헤라 하이드로 리플렉팅 크림 50ml", None, dict(brand_ko="헤라", category="cream")),
    ("라운드랩 독도 크림 80ml 대용량", None, dict(brand_ko="라운드랩", tags=["대용량"], category="cream")),

    # --- masks / pads ---
    ("메디힐 티트리 마스크팩 10매입", 9000, dict(brand_ko="메디힐", main=(10, "매"), category="mask_pack")),
    ("메디힐 에센셜 마스크팩 24ml 10매", None, dict(brand_ko="메디힐", category="mask_pack")),
    ("바이오던스 바이오 콜라겐 리얼 딥 마스크 4매", 16000, dict(brand_ko="바이오던스", main=(4, "매"), category="mask_pack")),
    ("넘버즈인 1번 마스크팩 5매입", None, dict(brand_ko="넘버즈인", main=(5, "매"), category="mask_pack")),
    ("아비브 약산성 pH 시트 마스크 30ml 10매", None, dict(brand_ko="아비브", category="mask_pack")),
    ("메디힐 마데카소사이드 패드 100매", None, dict(brand_ko="메디힐", main=(100, "매"))),
    ("토리든 다이브인 토너패드 60매", None, dict(brand_ko="토리든", main=(60, "매"), category="toner")),
    ("SNP 골드 콜라겐 마스크팩 10매", None, dict(brand_ko="SNP", category="mask_pack")),

    # --- cleansers ---
    ("라운드랩 독도 클렌저 150ml", 12000, dict(brand_ko="라운드랩", main=(150, "ml"), category="cleanser", unit_main=8000.0)),
    ("아누아 어성초 클렌징 오일 200ml", None, dict(brand_ko="아누아", category="cleanser")),
    ("마녀공장 퓨어 클렌징 오일 200ml", None, dict(brand_ko="마녀공장", category="cleanser")),
    ("비플레인 녹두 약산성 클렌징폼 80ml", None, dict(brand_ko="비플레인", category="cleanser")),
    ("바닐라코 클린잇제로 클렌징밤 100ml", None, dict(brand_ko="바닐라코", category="cleanser")),
    ("이니스프리 화산송이 모공 폼 150g", None, dict(brand_ko="이니스프리", main=(150, "g"))),
    ("코스알엑스 약산성 굿모닝 젤 클렌저 150ml 1+1", None, dict(brand_ko="코스알엑스", pack=2, total=300, category="cleanser")),
    ("헤이미쉬 올클린밤 120ml", None, dict(brand_ko="헤이미쉬")),

    # --- supplements ---
    ("락토핏 생유산균 골드 50포", 25000, dict(brand_ko="락토핏", main=(50, "포"), category="supplement")),
    ("고려은단 비타민C 1000 180정", None, dict(brand_ko="고려은단", main=(180, "정"), category="supplement")),
    ("종근당 비타민D 2000IU 90캡슐", None, dict(brand_ko="종근당", main=(90, "정"), category="supplement")),
    ("정관장 홍삼정 240g", None, dict(main=(240, "g"), category="supplement")),

    # --- makeup / hair / body ---
    ("롬앤 쥬시 래스팅 틴트", None, dict(brand_ko="롬앤", brand_en="rom&nd", category="other")),
    ("rom&nd Juicy Lasting Tint", None, dict(brand_ko="롬앤")),
    ("클리오 킬커버 쿠션", None, dict(brand_ko="클리오")),
    ("퓌 립앤치크 블러리 푸딩팟", None, dict(brand_ko="퓌")),
    ("어뮤즈 듀 틴트", None, dict(brand_ko="어뮤즈")),
    ("데이지크 섀도우 팔레트", None, dict(brand_ko="데이지크")),
    ("페리페라 잉크 무드 글로이 틴트", None, dict(brand_ko="페리페라")),
    ("3CE 벨벳 립 틴트", None, dict(brand_ko="3CE")),
    ("려 루트젠 샴푸 515ml", None, dict(brand_ko="려", main=(515, "ml"))),
    ("미쟝센 퍼펙트 세럼 80ml", None, dict(brand_ko="미쟝센", category="serum")),
    ("해피바스 바디워시 900ml", None, dict(brand_ko="해피바스", main=(900, "ml"))),
    ("온더바디 바디로션 400ml", None, dict(brand_ko="온더바디", category="cream")),
    ("닥터포헤어 폴리젠 샴푸 500ml", None, dict(brand_ko="닥터포헤어")),

    # --- units ---
    ("라운드랩 독도 토너 1L", None, dict(main=(1000, "ml"))),
    ("일리윤 세라마이드 아토 로션 1.5L", None, dict(main=(1500, "ml"))),
    ("설화수 자음생크림 60ml", None, dict(brand_ko="설화수", category="cream")),
    ("이니스프리 그린티 크림 0.5kg", None, dict(main=(500, "g"))),
    ("토리든 다이브인 세럼 50㎖", None, dict(main=(50, "ml"))),
    ("아누아 어성초 토너 ２５０ｍｌ", None, dict(main=(250, "ml"))),
    ("라운드랩 독도 토너 500 ml", None, dict(main=(500, "ml"))),
    ("메디힐 티트리 마스크 10매", None, dict(main=(10, "매"))),
    ("토리든 다이브인 세럼 50ml x 2", None, dict(main=(50, "ml"), pack=2, total=100)),
    ("토리든 다이브인 세럼 50ml*3", None, dict(pack=3, total=150)),
    ("조선미녀 선크림 50ml 3개입", None, dict(pack=3, total=150)),

    # --- promos / bonuses ---
    ("[단독기획] 아누아 어성초 토너 350ml+350ml 리필", None, dict(main=(350, "ml"), bonus_count=1, bonus_vols=[(350, "ml")], total=700, tags=["단독기획"])),
    ("토리든 다이브인 세럼 50ml 2+1", 30000, dict(pack=2, bonus_count=1, total=150, tags=["2+1"])),
    ("라운드랩 독도 토너 200ml 3+1", None, dict(pack=3, total=800, tags=["3+1"])),
    ("설화수 윤조에센스 90ml + 윤조에센스 15ml x 3", None, dict(main=(90, "ml"), bonus_vols=[(15, "ml")], total=135)),
    ("라네즈 립 슬리핑 마스크 20g + 미니 3g", None, dict(main=(20, "g"), bonus_vols=[(3, "g")], total=23, category="mask_pack")),
    ("이니스프리 그린티 세럼 80ml (미니 10ml 증정)", None, dict(main=(80, "ml"), bonus_vols=[(10, "ml")], total=90, tags=["증정"])),
    ("[리뉴얼] 이니스프리 그린티 씨드 세럼 80ml", None, dict(tags=["리뉴얼"])),
    ("[한정기획] 롬앤 쥬시 래스팅 틴트 + 미니 틴트", None, dict(tags=["한정기획"], bonus_count=1)),
    ("조선미녀 맑은쌀 선크림 50ml [기획세트]", None, dict(tags=["기획세트"])),
    ("아누아 어성초 토너 250ml + 키링 증정", None, dict(bonus_count=1, total=250, tags=["증정"])),
    ("닥터지 레드 블레미쉬 크림 70ml + 견본 2종", None, dict(bonus_count=1, total=70)),

    # --- food / consumer ---
    ("농심 신라면 120g 5개입", None, dict(brand_ko="농심", main=(120, "g"), pack=5, total=600)),
    ("오뚜기 진라면 매운맛 120g", None, dict(brand_ko="오뚜기", main=(120, "g"))),
    ("비비고 왕교자 1.05kg", None, dict(brand_ko="비비고", main=(1050, "g"))),
    ("햇반 백미 210g 12개", None, dict(brand_ko="햇반", main=(210, "g"), pack=12, total=2520)),
    ("삼양 불닭볶음면 140g", None, dict(brand_ko="삼양")),

    # --- edge cases ---
    ("", None, dict(brand_ko=None)),
    ("알수없는브랜드 토너 100ml", None, dict(brand_ko=None, main=(100, "ml"), category="toner")),
    ("라운드랩 독도 토너", None, dict(brand_ko="라운드랩", main=None)),
    ("Round Lab Dokdo Toner 500ml", None, dict(brand_ko="라운드랩", main=(500, "ml"))),
    ("Beauty of Joseon Relief Sun 50ml", None, dict(brand_ko="조선미녀")),
    ("  라운드랩   독도   토너   500ml  ", None, dict(name="독도 토너")),
    ("[무료배송] 토리든 다이브인 세럼 50ml", "22,000원", dict(brand_ko="토리든", unit_main=44000.0)),
    ("설화수 윤조에센스 6세대 90ml", 0, dict(unit_main=0.0)),
]
