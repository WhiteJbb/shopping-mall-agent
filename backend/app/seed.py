from sqlalchemy.orm import Session

from backend.app.models.product import Product


SEED_PRODUCTS = [
    {
        "name": "[런칭 포토리뷰 1만] 로지텍코리아 공식 G316 X 98 게이밍 키보드 블랙, 적축",
        "description": "2026-07-02 네이버 통합검색 '키보드 네이버 스토어' 쇼핑 카드 1위 상품입니다. 판매처: 로지텍공식스토어. 검색 노출가: 129,000원.",
        "category": "keyboard",
        "price": 129000,
        "stock": 30,
        "image_url": "/assets/product-images/keyboard-1.png",
        "tags": ["네이버상위 1위", "로지텍공식스토어", "키보드"],
    },
    {
        "name": "[포인트키캡 증정] 로지텍코리아 공식 G512 X 75 게이밍 키보드 블랙, 적축",
        "description": "2026-07-02 네이버 통합검색 '키보드 네이버 스토어' 쇼핑 카드 2위 상품입니다. 판매처: 로지텍공식스토어. 평점 4.88, 리뷰 41개 기준으로 노출되었습니다.",
        "category": "keyboard",
        "price": 249000,
        "stock": 24,
        "image_url": "/assets/product-images/keyboard-2.png",
        "tags": ["네이버상위 2위", "로지텍공식스토어", "평점 4.88"],
    },
    {
        "name": "저소음 사무실 사무용 게이밍 풀배열 컴퓨터 자판기 기계식 키감 조약돌 무소음 보글보글 키보드",
        "description": "2026-07-02 네이버 통합검색 '키보드 네이버 스토어' 쇼핑 카드 3위 상품입니다. 판매처: 맥스틸 공식스토어. 검색 노출가: 21,900원.",
        "category": "keyboard",
        "price": 21900,
        "stock": 18,
        "image_url": "/assets/product-images/keyboard-3.jpg",
        "tags": ["네이버상위 3위", "맥스틸 공식스토어", "평점 4.84"],
    },
    {
        "name": "[런칭 포토리뷰 1만] 로지텍코리아 공식 G304 X SUPERLIGHT 삼슈라 게이밍마우스 블랙",
        "description": "2026-07-02 네이버 통합검색 '마우스 네이버 스토어' 쇼핑 카드 1위 상품입니다. 판매처: 로지텍공식스토어. 평점 5.0, 리뷰 1개 기준으로 노출되었습니다.",
        "category": "mouse",
        "price": 109000,
        "stock": 30,
        "image_url": "/assets/product-images/mouse-1.png",
        "tags": ["네이버상위 1위", "로지텍공식스토어", "평점 5.0"],
    },
    {
        "name": "로지텍코리아 정품 G304 무선 게이밍 마우스",
        "description": "2026-07-02 네이버 통합검색 '마우스 네이버 스토어' 쇼핑 카드 2위 상품입니다. 판매처: 로지텍공식스토어. 평점 4.93, 리뷰 1.4만개 기준으로 노출되었습니다.",
        "category": "mouse",
        "price": 46900,
        "stock": 24,
        "image_url": "/assets/product-images/mouse-2.png",
        "tags": ["네이버상위 2위", "로지텍공식스토어", "리뷰 1.4만"],
    },
    {
        "name": "맥스틸 무소음 작은손 블루투스 무선 버티컬 마우스 인체공학 노트북 사무용 게이밍 저소음 맥북",
        "description": "2026-07-02 네이버 통합검색 '마우스 네이버 스토어' 쇼핑 카드 3위 상품입니다. 판매처: 맥스틸 공식스토어. 검색 노출가: 25,900원.",
        "category": "mouse",
        "price": 25900,
        "stock": 18,
        "image_url": "/assets/product-images/mouse-3.jpg",
        "tags": ["네이버상위 3위", "맥스틸 공식스토어", "평점 4.79"],
    },
    {
        "name": "FHD 무료업 이노스 삼탠바이미 32인치",
        "description": "2026-07-02 네이버 통합검색 '모니터 네이버 스토어' 쇼핑 카드 1위 상품입니다. 판매처: 이노스 스토어. 평점 4.85, 리뷰 2,504개 기준으로 노출되었습니다.",
        "category": "monitor",
        "price": 269000,
        "stock": 30,
        "image_url": "/assets/product-images/monitor-1.png",
        "tags": ["네이버상위 1위", "이노스 스토어", "리뷰 2,504"],
    },
    {
        "name": "이노스 삼탠바이미 무빙티비 109cm(43인치) FHD 화이트 스마트 이동식 TV 중소바이미",
        "description": "2026-07-02 네이버 통합검색 '모니터 네이버 스토어' 쇼핑 카드 2위 상품입니다. 판매처: 이노스 스토어. 평점 4.89, 리뷰 499개 기준으로 노출되었습니다.",
        "category": "monitor",
        "price": 399000,
        "stock": 24,
        "image_url": "/assets/product-images/monitor-2.png",
        "tags": ["네이버상위 2위", "이노스 스토어", "평점 4.89"],
    },
    {
        "name": "이노스 27QLS120M QHD IPS USB-C HDR 게이밍 멀티스탠드",
        "description": "2026-07-02 네이버 통합검색 '모니터 네이버 스토어' 쇼핑 카드 3위 상품입니다. 판매처: 이노스 스토어. 검색 노출가: 189,000원.",
        "category": "monitor",
        "price": 189000,
        "stock": 18,
        "image_url": "/assets/product-images/monitor-3.jpg",
        "tags": ["네이버상위 3위", "이노스 스토어", "평점 4.89"],
    },
    {
        "name": "NEW 폴리 보이저레전드 50 블루투스 이어폰",
        "description": "2026-07-02 네이버 통합검색 '이어폰 네이버 스토어' 쇼핑 카드 1위 상품입니다. 판매처: Poly 브랜드 스토어. 평점 4.81, 리뷰 2,002개 기준으로 노출되었습니다.",
        "category": "earphone",
        "price": 164000,
        "stock": 30,
        "image_url": "/assets/product-images/earphone-1.jpg",
        "tags": ["네이버상위 1위", "Poly 브랜드 스토어", "리뷰 2,002"],
    },
    {
        "name": "SHURE SE215 인이어 모니터링 이어폰",
        "description": "2026-07-02 네이버 통합검색 '이어폰 네이버 스토어' 쇼핑 카드 2위 상품입니다. 판매처: SHURE 스토어. 평점 4.85, 리뷰 666개 기준으로 노출되었습니다.",
        "category": "earphone",
        "price": 163000,
        "stock": 24,
        "image_url": "/assets/product-images/earphone-2.jpg",
        "tags": ["네이버상위 2위", "SHURE 스토어", "평점 4.85"],
    },
    {
        "name": "아이리버 오픈형 C타입 유선 이어폰 마이크 게이밍 줄 인이어 노트북 PC 컴퓨터 배그",
        "description": "2026-07-02 네이버 통합검색 '이어폰 네이버 스토어' 쇼핑 카드 3위 상품입니다. 판매처: 맥스틸 스토어. 검색 노출가: 9,900원.",
        "category": "earphone",
        "price": 9900,
        "stock": 18,
        "image_url": "/assets/product-images/earphone-3.jpg",
        "tags": ["네이버상위 3위", "맥스틸 스토어", "평점 4.61"],
    },
    {
        "name": "앤커 프라임 충전 스테이션 150W A1903",
        "description": "2026-07-02 네이버 통합검색 '충전기 네이버 스토어' 쇼핑 카드 1위 상품입니다. 판매처: 앤커 공식스토어. 검색 노출가: 95,900원.",
        "category": "charger",
        "price": 95900,
        "stock": 30,
        "image_url": "/assets/product-images/charger-1.png",
        "tags": ["네이버상위 1위", "앤커 공식스토어", "충전기"],
    },
    {
        "name": "[SKY] 필 GaN65 큐브 멀티충전기",
        "description": "2026-07-02 네이버 통합검색 '충전기 네이버 스토어' 쇼핑 카드 2위 상품입니다. 판매처: 스카이공식스토어. 검색 노출가: 14,990원.",
        "category": "charger",
        "price": 14990,
        "stock": 24,
        "image_url": "/assets/product-images/charger-2.jpg",
        "tags": ["네이버상위 2위", "스카이공식스토어", "GaN65"],
    },
    {
        "name": "(2년 A/S) 파워마스터 65W GaN PD PPS 접지 3포트 멀티 초고속 충전기",
        "description": "2026-07-02 네이버 통합검색 '충전기 네이버 스토어' 쇼핑 카드 3위 상품입니다. 판매처: 심상현의 스토어. 검색 노출가: 19,800원.",
        "category": "charger",
        "price": 19800,
        "stock": 18,
        "image_url": "/assets/product-images/charger-3.jpg",
        "tags": ["네이버상위 3위", "심상현의 스토어", "평점 4.94"],
    },
    {
        "name": "쿨러 노트북거치대 팰티어 쿨링패드 회전 스탠드",
        "description": "2026-07-02 네이버 통합검색 '노트북 액세서리 네이버 스토어' 쇼핑 카드 1위 상품입니다. 판매처: 감성공장스토어. 평점 4.86, 리뷰 99개 기준으로 노출되었습니다.",
        "category": "laptop_accessory",
        "price": 43900,
        "stock": 30,
        "image_url": "/assets/product-images/laptop-accessory-1.jpg",
        "tags": ["네이버상위 1위", "감성공장스토어", "평점 4.86"],
    },
    {
        "name": "높이조절 노트북 거치대 더블지지대 각도조절",
        "description": "2026-07-02 네이버 통합검색 '노트북 액세서리 네이버 스토어' 쇼핑 카드 2위 상품입니다. 판매처: 감성공장스토어. 평점 4.8, 리뷰 601개 기준으로 노출되었습니다.",
        "category": "laptop_accessory",
        "price": 23900,
        "stock": 24,
        "image_url": "/assets/product-images/laptop-accessory-2.jpg",
        "tags": ["네이버상위 2위", "감성공장스토어", "리뷰 601"],
    },
    {
        "name": "모락 시뮬러S 알루미늄 메탈 접이식 맥북 게이밍 노트북 거치대 받침대",
        "description": "2026-07-02 네이버 통합검색 '노트북 액세서리 네이버 스토어' 쇼핑 카드 3위 상품입니다. 판매처: 모락스토어. 검색 노출가: 21,900원.",
        "category": "laptop_accessory",
        "price": 21900,
        "stock": 18,
        "image_url": "/assets/product-images/laptop-accessory-3.jpg",
        "tags": ["네이버상위 3위", "모락스토어", "평점 4.85"],
    },
]


def seed_products(db: Session) -> None:
    if db.query(Product).count() > 0:
        return

    for item in SEED_PRODUCTS:
        db.add(
            Product(
                name=item["name"],
                description=item["description"],
                category=item["category"],
                price=item["price"],
                stock=item["stock"],
                image_url=item["image_url"],
                tags=item["tags"],
            )
        )
    db.commit()
