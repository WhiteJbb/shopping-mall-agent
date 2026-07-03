from datetime import datetime, timezone

from sqlalchemy.orm import Session

from backend.app.models.inquiry import Inquiry
from backend.app.models.product import Product
from backend.app.models.review import Review


SEED_PRODUCTS = [
    {
        "name": "[런칭 포토리뷰 1만] 로지텍코리아 공식 G316 X 98 게이밍 키보드 블랙, 적축",
        "description": "98% 배열로 크기를 줄이면서도 방향키와 주요 기능키를 그대로 유지한 로지텍 정품 기계식 게이밍 키보드입니다. 적축 스위치를 채택해 타건감이 가볍고 소음이 적어 사무 공간과 게이밍 데스크 모두에 어울립니다.",
        "category": "keyboard",
        "price": 129000,
        "stock": 30,
        "image_url": "assets/product-images/keyboard-1.png",
        "tags": ["네이버상위 1위", "로지텍공식스토어", "키보드"],
        "reviews": [
            {"author": "김**", "rating": 5, "content": "적축이라 타건 소리가 부담스럽지 않고 키압도 적당해서 장시간 타이핑해도 손목이 편합니다."},
            {"author": "이**", "rating": 5, "content": "98% 배열이라 책상 공간을 꽤 아낄 수 있는데도 방향키가 그대로 있어서 게임할 때 불편함이 없어요."},
            {"author": "박**", "rating": 4, "content": "마감은 만족스러운데 각인이 살짝 반사돼서 조명 각도에 따라 눈부실 때가 있습니다."},
        ],
        "inquiries": [
            {"author": "최**", "question": "윈도우/맥 둘 다 호환되나요?", "answer": "네, 유선 USB 연결 기준으로 윈도우와 macOS 모두에서 기본 키 입력이 정상 동작합니다. 다만 일부 미디어 키는 OS에 따라 매핑이 다를 수 있습니다."},
            {"author": "정**", "question": "키캡 재질이 궁금합니다.", "answer": "이중사출(더블샷) PBT 키캡을 사용해 장시간 사용해도 각인이 잘 지워지지 않습니다."},
        ],
    },
    {
        "name": "[포인트키캡 증정] 로지텍코리아 공식 G512 X 75 게이밍 키보드 블랙, 적축",
        "description": "75% 컴팩트 배열에 알루미늄 상판을 적용한 로지텍 상위 라인업 기계식 키보드입니다. 손목 받침대가 기본 포함되어 있어 장시간 작업이나 게임에도 손목 피로를 줄여줍니다.",
        "category": "keyboard",
        "price": 249000,
        "stock": 24,
        "image_url": "assets/product-images/keyboard-2.png",
        "tags": ["네이버상위 2위", "로지텍공식스토어", "평점 4.88"],
        "reviews": [
            {"author": "강**", "rating": 5, "content": "알루미늄 상판 덕분에 타건할 때 통울림이 없고 고급스러운 느낌이 확실히 다릅니다."},
            {"author": "조**", "rating": 5, "content": "손목 받침대가 자석으로 붙는 방식이라 탈부착이 편하고 각도도 딱 맞아요."},
            {"author": "윤**", "rating": 4, "content": "가격대가 있는 만큼 품질은 좋은데, RGB 소프트웨어 설정이 처음엔 조금 복잡했습니다."},
        ],
        "inquiries": [
            {"author": "장**", "question": "무선으로도 쓸 수 있나요?", "answer": "이 구성은 유선 전용 모델입니다. 무선 연결이 필요하시면 로지텍 G913 라인업을 확인해 주세요."},
            {"author": "임**", "question": "키캡 커스텀이 가능한가요?", "answer": "표준 크로스축 스템을 사용해 서드파티 PBT/ABS 키캡으로 교체가 가능합니다."},
        ],
    },
    {
        "name": "저소음 사무실 사무용 게이밍 풀배열 컴퓨터 자판기 기계식 키감 조약돌 무소음 보글보글 키보드",
        "description": "정전용량 무접점 방식으로 소음을 크게 줄인 풀배열 키보드입니다. 회의실이나 사무실처럼 조용한 공간에서도 눈치 보지 않고 타이핑할 수 있도록 설계됐습니다.",
        "category": "keyboard",
        "price": 21900,
        "stock": 18,
        "image_url": "assets/product-images/keyboard-3.jpg",
        "tags": ["네이버상위 3위", "맥스틸 공식스토어", "평점 4.84"],
        "reviews": [
            {"author": "한**", "rating": 5, "content": "가격 대비 소음 억제가 정말 잘 되어 있어서 재택근무 화상회의 중에도 부담 없이 타이핑합니다."},
            {"author": "오**", "rating": 4, "content": "타건감은 무난한 편인데 저가형이라 그런지 키 텐션이 살짝 아쉬운 부분도 있어요."},
            {"author": "김**", "rating": 5, "content": "이 가격에 풀배열 무소음이면 가성비 최고입니다. 사무실 동료들도 조용하다고 신기해했어요."},
        ],
        "inquiries": [
            {"author": "이**", "question": "숫자패드(넘버패드)도 포함된 풀배열인가요?", "answer": "네, 텐키를 포함한 풀배열 구성이라 엑셀 등 숫자 입력 작업에도 편리합니다."},
            {"author": "박**", "question": "케이블 길이가 어느 정도 되나요?", "answer": "약 1.5m 길이의 USB 유선 케이블이 포함되어 있습니다."},
        ],
    },
    {
        "name": "[런칭 포토리뷰 1만] 로지텍코리아 공식 G304 X SUPERLIGHT 삼슈라 게이밍마우스 블랙",
        "description": "63g의 초경량 무선 게이밍 마우스로, 손목 피로를 최소화하면서도 고정밀 센서로 빠른 에임이 필요한 FPS 게임에 적합합니다.",
        "category": "mouse",
        "price": 109000,
        "stock": 30,
        "image_url": "assets/product-images/mouse-1.png",
        "tags": ["네이버상위 1위", "로지텍공식스토어", "평점 5.0"],
        "reviews": [
            {"author": "최**", "rating": 5, "content": "무게가 정말 가벼워서 손목 스냅으로 에임하기 훨씬 수월해졌습니다."},
            {"author": "정**", "rating": 5, "content": "무선인데도 딜레이를 거의 느끼지 못했고 배터리도 생각보다 오래 갑니다."},
            {"author": "강**", "rating": 4, "content": "성능은 만족스러운데 손이 큰 편이라 그립감이 살짝 작게 느껴졌어요."},
        ],
        "inquiries": [
            {"author": "조**", "question": "배터리는 얼마나 지속되나요?", "answer": "일반적인 사용 기준으로 완충 시 약 70시간 정도 사용 가능합니다."},
            {"author": "윤**", "question": "손 크기가 작은 편인데 그립하기 괜찮을까요?", "answer": "본체 길이가 짧은 편이라 클로/팁 그립 사용자에게 특히 잘 맞는 편입니다."},
        ],
    },
    {
        "name": "로지텍코리아 정품 G304 무선 게이밍 마우스",
        "description": "가성비로 꾸준히 사랑받는 로지텍 무선 게이밍 마우스입니다. AA건전지 하나로 오래 사용할 수 있어 배터리 걱정 없이 데일리로 쓰기 좋습니다.",
        "category": "mouse",
        "price": 46900,
        "stock": 24,
        "image_url": "assets/product-images/mouse-2.png",
        "tags": ["네이버상위 2위", "로지텍공식스토어", "리뷰 1.4만"],
        "reviews": [
            {"author": "장**", "rating": 5, "content": "건전지 하나로 몇 달을 쓰는 게 실화인가 싶을 정도로 배터리 지속력이 좋습니다."},
            {"author": "임**", "rating": 5, "content": "가격은 저렴한데 센서 정확도는 상위 라인업과 큰 차이를 못 느꼈어요."},
            {"author": "한**", "rating": 4, "content": "전체적으로 만족하는데 무게가 살짝 가벼워서 묵직한 그립감을 좋아하면 아쉬울 수 있어요."},
        ],
        "inquiries": [
            {"author": "오**", "question": "usb 리시버 분실 시 별도 구매가 가능한가요?", "answer": "네, 로지텍 정품 리시버는 별도 구매가 가능하며 고객센터를 통해 안내해 드립니다."},
            {"author": "김**", "question": "맥북에서도 사용 가능한가요?", "answer": "USB 리시버 방식이라 맥북을 포함한 대부분의 PC/노트북에서 별도 드라이버 없이 사용 가능합니다."},
        ],
    },
    {
        "name": "맥스틸 무소음 작은손 블루투스 무선 버티컬 마우스 인체공학 노트북 사무용 게이밍 저소음 맥북",
        "description": "손목을 자연스러운 각도로 잡아주는 인체공학 버티컬 디자인 마우스입니다. 클릭 소음을 줄인 무소음 스위치를 적용해 도서관이나 사무실에서도 편하게 사용할 수 있습니다.",
        "category": "mouse",
        "price": 25900,
        "stock": 18,
        "image_url": "assets/product-images/mouse-3.jpg",
        "tags": ["네이버상위 3위", "맥스틸 공식스토어", "평점 4.79"],
        "reviews": [
            {"author": "이**", "rating": 5, "content": "손목 터널증후군 때문에 버티컬 마우스로 바꿨는데 확실히 손목 부담이 줄었습니다."},
            {"author": "박**", "rating": 4, "content": "손이 작은 편인데 사이즈가 딱 맞아서 편하게 잡을 수 있었어요."},
            {"author": "최**", "rating": 5, "content": "무소음이라 새벽에 작업할 때도 클릭 소리 신경 안 써도 돼서 좋습니다."},
        ],
        "inquiries": [
            {"author": "정**", "question": "블루투스와 usb 동글 중 어떤 방식인가요?", "answer": "블루투스와 2.4GHz USB 동글 두 가지 연결 방식을 모두 지원합니다."},
            {"author": "강**", "question": "왼손잡이도 사용 가능한가요?", "answer": "우측 그립 전용 버티컬 디자인이라 왼손잡이 사용자에게는 권장하지 않습니다."},
        ],
    },
    {
        "name": "FHD 무료업 이노스 삼탠바이미 32인치",
        "description": "32인치 대화면 FHD 해상도 모니터로 영상 시청이나 문서 작업처럼 넓은 화면이 필요한 용도에 적합합니다. 벽걸이 거치와 스탠드 거치를 모두 지원합니다.",
        "category": "monitor",
        "price": 269000,
        "stock": 30,
        "image_url": "assets/product-images/monitor-1.png",
        "tags": ["네이버상위 1위", "이노스 스토어", "리뷰 2,504"],
        "reviews": [
            {"author": "조**", "rating": 5, "content": "화면이 커서 유튜브나 넷플릭스 볼 때 몰입감이 확실히 다릅니다."},
            {"author": "윤**", "rating": 4, "content": "가성비 32인치로는 만족스러운데 FHD라 텍스트가 또렷하진 않아서 문서 작업 위주면 QHD를 추천합니다."},
            {"author": "장**", "rating": 5, "content": "벽걸이로 설치했는데 베사홀 규격이 정확히 맞아서 설치가 수월했습니다."},
        ],
        "inquiries": [
            {"author": "임**", "question": "스피커가 내장되어 있나요?", "answer": "네, 자체 스피커가 내장되어 있어 별도 스피커 없이도 소리를 들을 수 있습니다."},
            {"author": "한**", "question": "게임용으로 써도 괜찮을까요?", "answer": "주사율이 60Hz 표준형 패널이라 일반 게임이나 캐주얼 게이밍에는 무리 없지만, 고주사율 경쟁 게임에는 적합하지 않습니다."},
        ],
    },
    {
        "name": "이노스 삼탠바이미 무빙티비 109cm(43인치) FHD 화이트 스마트 이동식 TV 중소바이미",
        "description": "바퀴가 달린 이동형 스탠드에 탑재된 43인치 스마트 TV입니다. 거실, 침실, 사무 공간을 오가며 자유롭게 이동해 사용할 수 있습니다.",
        "category": "monitor",
        "price": 399000,
        "stock": 24,
        "image_url": "assets/product-images/monitor-2.png",
        "tags": ["네이버상위 2위", "이노스 스토어", "평점 4.89"],
        "reviews": [
            {"author": "오**", "rating": 5, "content": "바퀴가 달려 있어서 방마다 옮겨가며 볼 수 있는 게 정말 편리합니다."},
            {"author": "김**", "rating": 5, "content": "스마트 TV 기능이 내장돼 있어서 별도 셋톱박스 없이 OTT 앱을 바로 쓸 수 있어요."},
            {"author": "이**", "rating": 4, "content": "화질은 무난한데 화이트 색상이라 먼지가 눈에 잘 띄는 편입니다."},
        ],
        "inquiries": [
            {"author": "박**", "question": "모니터로도 사용 가능한가요?", "answer": "HDMI 입력을 지원해 PC나 노트북을 연결해 모니터 겸용으로도 사용 가능합니다."},
            {"author": "최**", "question": "이동식 스탠드 조립이 어렵나요?", "answer": "기본 공구로 20~30분 내외면 조립 가능한 수준이며, 상세 설명서가 동봉되어 있습니다."},
        ],
    },
    {
        "name": "이노스 27QLS120M QHD IPS USB-C HDR 게이밍 멀티스탠드",
        "description": "QHD 해상도와 120Hz 주사율을 지원하는 IPS 패널 게이밍 모니터입니다. USB-C 하나로 영상과 전력을 동시에 전달할 수 있어 노트북 연결이 간편합니다.",
        "category": "monitor",
        "price": 189000,
        "stock": 18,
        "image_url": "assets/product-images/monitor-3.jpg",
        "tags": ["네이버상위 3위", "이노스 스토어", "평점 4.89"],
        "reviews": [
            {"author": "정**", "rating": 5, "content": "USB-C 한 선으로 노트북 화면 출력과 충전이 동시에 돼서 책상이 깔끔해졌습니다."},
            {"author": "강**", "rating": 5, "content": "120Hz라 화면 전환이 부드럽고 QHD라 글자도 또렷해서 작업용으로도 게임용으로도 만족합니다."},
            {"author": "조**", "rating": 4, "content": "전체적으로 좋은데 HDR 밝기가 아주 강렬한 수준은 아니라서 기대치를 낮추는 게 좋습니다."},
        ],
        "inquiries": [
            {"author": "윤**", "question": "맥북 프로 연결 시 120Hz가 정상 지원되나요?", "answer": "USB-C(DP Alt) 연결 시 기기와 케이블 사양에 따라 다르나, 대부분의 최신 맥북 프로에서 120Hz 출력이 정상 확인됐습니다."},
            {"author": "장**", "question": "높이 조절이 가능한 스탠드인가요?", "answer": "네, 높이/틸트 조절이 가능한 멀티스탠드가 기본 포함되어 있습니다."},
        ],
    },
    {
        "name": "NEW 폴리 보이저레전드 50 블루투스 이어폰",
        "description": "콜센터급 노이즈 캔슬링 마이크를 탑재한 비즈니스용 블루투스 이어폰입니다. 화상회의나 전화 업무가 많은 사무직에게 특히 적합합니다.",
        "category": "earphone",
        "price": 164000,
        "stock": 30,
        "image_url": "assets/product-images/earphone-1.jpg",
        "tags": ["네이버상위 1위", "Poly 브랜드 스토어", "리뷰 2,002"],
        "reviews": [
            {"author": "임**", "rating": 5, "content": "화상회의를 자주 하는데 상대방이 목소리가 훨씬 또렷하게 들린다고 합니다."},
            {"author": "한**", "rating": 5, "content": "한쪽 이어버드형이라 오래 착용해도 귀에 부담이 적고 배터리도 넉넉합니다."},
            {"author": "오**", "rating": 4, "content": "통화 품질은 최고인데 음악 감상용으로는 음질이 특별히 뛰어나진 않습니다."},
        ],
        "inquiries": [
            {"author": "김**", "question": "PC와 스마트폰 동시 연결이 가능한가요?", "answer": "네, 멀티포인트 기능을 지원해 PC와 스마트폰에 동시에 연결하고 자동으로 전환할 수 있습니다."},
            {"author": "이**", "question": "충전 케이스가 포함되어 있나요?", "answer": "네, 휴대용 충전 케이스가 기본 구성품으로 포함되어 있습니다."},
        ],
    },
    {
        "name": "SHURE SE215 인이어 모니터링 이어폰",
        "description": "무대용 모니터링 이어폰으로 유명한 SHURE의 정품 인이어 이어폰입니다. 차음성이 뛰어나 주변 소음이 많은 환경에서도 몰입감 있는 감상이 가능합니다.",
        "category": "earphone",
        "price": 163000,
        "stock": 24,
        "image_url": "assets/product-images/earphone-2.jpg",
        "tags": ["네이버상위 2위", "SHURE 스토어", "평점 4.85"],
        "reviews": [
            {"author": "박**", "rating": 5, "content": "차음이 정말 뛰어나서 지하철에서도 볼륨을 크게 안 올려도 될 정도입니다."},
            {"author": "최**", "rating": 5, "content": "저음이 단단하고 중저음 밸런스가 좋아서 오래 들어도 피로하지 않습니다."},
            {"author": "정**", "rating": 4, "content": "음질은 정말 만족스러운데 케이블이 탈착식이라 초반에 연결이 살짝 헐거운 느낌이 있었습니다."},
        ],
        "inquiries": [
            {"author": "강**", "question": "케이블 교체가 가능한 모델인가요?", "answer": "네, MMCX 탈착식 케이블 구조라 케이블 단선 시 교체가 가능합니다."},
            {"author": "조**", "question": "마이크가 내장되어 있나요?", "answer": "기본 구성은 마이크가 없는 모니터링 전용이며, 통화가 필요하시면 리모컨/마이크 케이블 옵션을 함께 구매하실 수 있습니다."},
        ],
    },
    {
        "name": "아이리버 오픈형 C타입 유선 이어폰 마이크 게이밍 줄 인이어 노트북 PC 컴퓨터 배그",
        "description": "C타입 단자를 지원하는 가벼운 유선 이어폰으로, 배터리 걱정 없이 저렴한 가격에 게임 보이스챗이나 통화에 활용하기 좋습니다.",
        "category": "earphone",
        "price": 9900,
        "stock": 18,
        "image_url": "assets/product-images/earphone-3.jpg",
        "tags": ["네이버상위 3위", "맥스틸 스토어", "평점 4.61"],
        "reviews": [
            {"author": "윤**", "rating": 4, "content": "만원도 안 하는 가격에 마이크 성능이 이 정도면 충분히 만족스럽습니다."},
            {"author": "장**", "rating": 5, "content": "게임할 때 팀원 목소리도 잘 들리고 제 목소리도 또렷하게 전달된다고 합니다."},
            {"author": "임**", "rating": 4, "content": "가격 대비 훌륭한데 유선이다 보니 줄 관리가 조금 신경 쓰이는 편입니다."},
        ],
        "inquiries": [
            {"author": "한**", "question": "아이폰에서도 사용 가능한가요?", "answer": "C타입 단자 기준으로 C타입 포트를 지원하는 기기에서 사용 가능합니다. 라이트닝 단자 아이폰은 별도 젠더가 필요합니다."},
            {"author": "오**", "question": "볼륨 조절 버튼이 있나요?", "answer": "네, 케이블 중간에 볼륨 조절과 마이크 음소거가 가능한 리모컨이 달려 있습니다."},
        ],
    },
    {
        "name": "앤커 프라임 충전 스테이션 150W A1903",
        "description": "150W 고출력을 지원하는 앤커 데스크용 충전 스테이션으로, 노트북과 스마트폰, 태블릿까지 여러 기기를 동시에 충전할 수 있는 멀티포트 충전기입니다.",
        "category": "charger",
        "price": 95900,
        "stock": 30,
        "image_url": "assets/product-images/charger-1.png",
        "tags": ["네이버상위 1위", "앤커 공식스토어", "충전기"],
        "reviews": [
            {"author": "김**", "rating": 5, "content": "노트북, 아이패드, 폰까지 한 번에 꽂아도 충전 속도가 눈에 띄게 줄지 않아서 만족합니다."},
            {"author": "이**", "rating": 5, "content": "디스플레이로 출력 와트를 확인할 수 있어서 포트별로 얼마나 나가는지 체크하기 편해요."},
            {"author": "박**", "rating": 4, "content": "성능은 훌륭한데 본체 크기가 생각보다 커서 책상 공간을 조금 차지합니다."},
        ],
        "inquiries": [
            {"author": "최**", "question": "맥북 프로 16인치도 완속 충전이 가능한가요?", "answer": "네, 단일 포트 사용 시 최대 140W까지 출력되어 맥북 프로 16인치도 정상 속도로 충전됩니다."},
            {"author": "정**", "question": "포트 구성이 어떻게 되나요?", "answer": "USB-C 포트 3개와 USB-A 포트 1개로 총 4포트를 지원합니다."},
        ],
    },
    {
        "name": "[SKY] 필 GaN65 큐브 멀티충전기",
        "description": "손바닥만 한 큐브 크기에 65W GaN 고속충전을 담은 휴대용 멀티충전기입니다. 부피가 작아 파우치나 가방에 넣고 다니기 좋습니다.",
        "category": "charger",
        "price": 14990,
        "stock": 24,
        "image_url": "assets/product-images/charger-2.jpg",
        "tags": ["네이버상위 2위", "스카이공식스토어", "GaN65"],
        "reviews": [
            {"author": "강**", "rating": 5, "content": "크기가 정말 작은데 65W가 나온다는 게 신기할 정도입니다. 휴대성이 최고예요."},
            {"author": "조**", "rating": 4, "content": "출장 다닐 때 하나로 노트북 충전기를 대체할 수 있어서 짐이 줄었습니다."},
            {"author": "윤**", "rating": 5, "content": "발열도 생각보다 적고 야무지게 잘 만들어진 느낌입니다."},
        ],
        "inquiries": [
            {"author": "장**", "question": "듀얼 포트로 동시 사용 시 출력이 어떻게 되나요?", "answer": "두 포트를 동시에 사용하면 자동으로 출력이 분배되며, 최대 합산 65W까지 지원합니다."},
            {"author": "임**", "question": "해외에서도 사용 가능한가요?", "answer": "입력 전압이 100~240V를 지원해 별도 변압기 없이 해외에서도 사용 가능합니다(플러그 모양은 국가별 젠더 필요)."},
        ],
    },
    {
        "name": "(2년 A/S) 파워마스터 65W GaN PD PPS 접지 3포트 멀티 초고속 충전기",
        "description": "접지 단자를 갖춘 3포트 GaN 충전기로 안전성과 속도를 모두 챙긴 가정용/사무용 멀티충전기입니다. 2년 무상 A/S를 제공해 안심하고 오래 사용할 수 있습니다.",
        "category": "charger",
        "price": 19800,
        "stock": 18,
        "image_url": "assets/product-images/charger-3.jpg",
        "tags": ["네이버상위 3위", "심상현의 스토어", "평점 4.94"],
        "reviews": [
            {"author": "한**", "rating": 5, "content": "접지가 되어 있어서 감전 걱정 없이 안심하고 사용할 수 있는 점이 마음에 듭니다."},
            {"author": "오**", "rating": 5, "content": "2년 A/S라는 게 이 가격대에서는 드문 혜택이라 믿고 구매했습니다."},
            {"author": "김**", "rating": 4, "content": "충전 속도는 만족스러운데 3구 모두 사용하면 발열이 살짝 있는 편입니다."},
        ],
        "inquiries": [
            {"author": "이**", "question": "PPS 프로토콜이 지원되면 갤럭시 초고속 충전도 되나요?", "answer": "네, PPS를 지원해 갤럭시 스마트폰의 초고속 충전 규격에도 정상 대응합니다."},
            {"author": "박**", "question": "A/S는 어떻게 신청하나요?", "answer": "제품 동봉 보증서의 고객센터 연락처로 접수하시면 2년 이내 무상 교환/수리가 가능합니다."},
        ],
    },
    {
        "name": "쿨러 노트북거치대 팰티어 쿨링패드 회전 스탠드",
        "description": "팰티어 소자를 이용한 능동 냉각 기능이 포함된 노트북 거치대입니다. 발열이 심한 고사양 작업이나 장시간 게임 시 노트북 온도를 낮춰줍니다.",
        "category": "laptop_accessory",
        "price": 43900,
        "stock": 30,
        "image_url": "assets/product-images/laptop-accessory-1.jpg",
        "tags": ["네이버상위 1위", "감성공장스토어", "평점 4.86"],
        "reviews": [
            {"author": "최**", "rating": 5, "content": "영상 렌더링할 때 노트북이 많이 뜨거워졌는데 이거 쓰고 나서 온도가 확실히 낮아졌습니다."},
            {"author": "정**", "rating": 4, "content": "냉각 효과는 좋은데 팬 소음이 조금 있어서 조용한 환경에서는 신경 쓰일 수 있어요."},
            {"author": "강**", "rating": 5, "content": "회전 스탠드라 각도 조절이 자유로워서 화상회의할 때 카메라 각도 잡기도 편합니다."},
        ],
        "inquiries": [
            {"author": "조**", "question": "USB 전원만으로 작동하나요?", "answer": "네, USB-A 포트에 연결해 전원을 공급받는 방식이라 별도 어댑터가 필요 없습니다."},
            {"author": "윤**", "question": "17인치 노트북도 올려도 되나요?", "answer": "최대 17인치까지 거치 가능하도록 설계되어 있습니다."},
        ],
    },
    {
        "name": "높이조절 노트북 거치대 더블지지대 각도조절",
        "description": "높이와 각도를 자유롭게 조절할 수 있는 알루미늄 노트북 거치대입니다. 모니터 눈높이에 맞춰 거북목을 예방하고 싶은 재택근무자에게 적합합니다.",
        "category": "laptop_accessory",
        "price": 23900,
        "stock": 24,
        "image_url": "assets/product-images/laptop-accessory-2.jpg",
        "tags": ["네이버상위 2위", "감성공장스토어", "리뷰 601"],
        "reviews": [
            {"author": "장**", "rating": 5, "content": "노트북 높이를 눈높이까지 올리니 목과 어깨 통증이 확실히 줄었습니다."},
            {"author": "임**", "rating": 5, "content": "더블 지지대라 거치가 안정적이고 흔들림이 거의 없습니다."},
            {"author": "한**", "rating": 4, "content": "기능은 좋은데 완전히 접었을 때 부피가 생각보다 조금 있는 편입니다."},
        ],
        "inquiries": [
            {"author": "오**", "question": "맥북 에어 13인치도 거치 가능한가요?", "answer": "네, 11~17인치 노트북까지 폭넓게 거치 가능한 구조입니다."},
            {"author": "김**", "question": "접이식이라 휴대도 가능한가요?", "answer": "완전히 접히는 구조라 가방에 넣어 휴대하실 수 있습니다."},
        ],
    },
    {
        "name": "모락 시뮬러S 알루미늄 메탈 접이식 맥북 게이밍 노트북 거치대 받침대",
        "description": "얇고 가벼운 알루미늄 소재로 만든 접이식 노트북 받침대입니다. 휴대성이 뛰어나 카페나 출장지에서도 부담 없이 펼쳐 쓸 수 있습니다.",
        "category": "laptop_accessory",
        "price": 21900,
        "stock": 18,
        "image_url": "assets/product-images/laptop-accessory-3.jpg",
        "tags": ["네이버상위 3위", "모락스토어", "평점 4.85"],
        "reviews": [
            {"author": "이**", "rating": 5, "content": "무게가 가벼워서 노트북 가방에 넣고 다녀도 부담이 없습니다."},
            {"author": "박**", "rating": 4, "content": "디자인이 깔끔하고 알루미늄 재질이라 견고한 느낌인데, 하중이 큰 노트북은 살짝 눌리는 느낌이 있어요."},
            {"author": "최**", "rating": 5, "content": "카페에서 작업할 때 자주 쓰는데 접었다 펼치는 게 정말 간편합니다."},
        ],
        "inquiries": [
            {"author": "정**", "question": "미끄럼 방지 처리가 되어 있나요?", "answer": "네, 노트북이 닿는 면과 바닥면 모두 실리콘 패드가 부착되어 미끄러짐을 방지합니다."},
            {"author": "강**", "question": "최대 하중이 어느 정도인가요?", "answer": "일반적인 15인치급 노트북 무게 기준까지 안정적으로 지지하도록 설계되었습니다."},
        ],
    },
]


def seed_products(db: Session) -> None:
    if db.query(Product).count() > 0:
        return

    for item in SEED_PRODUCTS:
        product = Product(
            name=item["name"],
            description=item["description"],
            category=item["category"],
            price=item["price"],
            stock=item["stock"],
            image_url=item["image_url"],
            tags=item["tags"],
        )
        db.add(product)
        db.flush()

        for review in item.get("reviews", []):
            db.add(
                Review(
                    product_id=product.id,
                    author_name=review["author"],
                    rating=review["rating"],
                    content=review["content"],
                )
            )

        for inquiry in item.get("inquiries", []):
            answer = inquiry.get("answer")
            db.add(
                Inquiry(
                    product_id=product.id,
                    author_name=inquiry["author"],
                    question=inquiry["question"],
                    answer=answer,
                    answered_at=datetime.now(timezone.utc) if answer else None,
                )
            )

    db.commit()
