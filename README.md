# 📋 네이버 블로그 트렌드 키워드 자동화 시스템

네이버 '크리에이터 어드바이저'의 트렌드 키워드를 자동 수집하고, 블로그 작성에 최적화된 키워드를 추천하는 시스템입니다.

---

## ✨ 주요 기능

- 🔍 **트렌드 키워드 수집**: 네이버 크리에이터 어드바이저에서 인기 키워드 자동 수집
- 📊 **검색량 분석**: 네이버 검색광고 API를 통한 검색량/경쟁강도 데이터 보강
- 🎯 **키워드 추천**: 검색량, 경쟁강도 기반 최적 키워드 자동 추천
- 🔗 **연관 키워드 확장**: 기존 키워드의 연관 검색어를 재귀적으로 수집
- ✍️ **블로그 자동 생성**: Gemini를 활용한 블로그 초안 자동 작성
- 🖥️ **웹 UI**: Streamlit 기반의 사용자 친화적 웹 인터페이스

---

## 📁 폴더 구조

```
blog_keyword_search/
│
├── 📄 app.py                   # ⭐ Streamlit 웹 UI (메인 인터페이스)
│
├── 📂 src/                     # 애플리케이션 소스 코드
│   ├── __init__.py
│   ├── scraper.py              # 트렌드 데이터 수집
│   ├── enricher.py             # 검색량 데이터 보강
│   ├── keyword_recommender.py  # 키워드 추천
│   ├── auto_blogger.py         # 자동 블로그 생성
│   ├── recursion_search.py     # 연관 키워드 재귀 수집
│   │
│   └── 📂 db/                  # 데이터베이스 관련 모듈
│       ├── __init__.py
│       ├── database.py         # DB 유틸리티
│       ├── init_db.py          # DB 초기화
│       └── db_checker.py       # DB 상태 확인
│
├── 📂 scripts/                 # 실행 스크립트
│   ├── run_workflow.py         # 메인 워크플로우 실행
│   └── manual_feeder.py        # 수동 키워드 입력
│
├── 📂 data/                    # 데이터 파일
│   ├── trends.db               # SQLite 데이터베이스
│   ├── keywords.json           # 수동 입력용 키워드 파일
│   └── blog_draft.md           # 생성된 블로그 초안
│
├── 📂 docs/                    # 문서
│   ├── AGENT.md                # AI 에이전트 가이드
│   ├── MANUAL_GUIDE.md         # 수동 사용 가이드
│   ├── SCRAPER_WRITE_BLOG.md   # 스크래퍼 & 블로그 작성 가이드
│   ├── Spec.md                 # 기술 명세서
│   └── Task.md                 # 작업 목록
│
├── 📄 requirements.txt         # 의존성 패키지
├── 📄 .env                     # 환경 변수 (직접 생성 필요)
└── 📄 README.md                # 이 파일
```

---

## 🚀 빠른 시작

### 1. 환경 설정

```bash
# 의존성 설치
pip install -r requirements.txt

# .env 파일 생성
cp .env.example .env  # 또는 직접 생성
```

### 2. `.env` 파일 설정

```env
# 네이버 크리에이터 어드바이저 쿠키 (트렌드 수집용)
NAVER_COOKIE=NID_AUT=xxx; NID_SES=xxx; ...

# 네이버 검색광고 API (검색량 보강용)
NAVER_API_KEY=your_api_key
NAVER_SECRET_KEY=your_secret_key
NAVER_CUSTOMER_ID=your_customer_id
```

### 3. DB 초기화

```bash
python -m src.db.init_db
```

### 4. 웹 UI 실행 ⭐ (권장)

```bash
streamlit run app.py
```

웹 브라우저에서 `http://localhost:8501`로 접속하여 다음 기능을 사용할 수 있습니다:
- 📋 워크플로우 실행 (트렌드 수집 → 키워드 추천)
- ⚡ 빠른 데이터 수집 (원하는 일수만큼 빠르게 수집)
- 📊 DB 데이터 조회 및 CSV 다운로드
- 🔍 연관 키워드 검색
- ⚙️ 환경 변수 설정 (사이드바)
- 🗄️ DB 초기화 관리

### 5. CLI로 워크플로우 실행

```bash
python scripts/run_workflow.py
```

이 명령 하나로:
1. ✅ 트렌드 데이터 수집
2. ✅ DB 상태 확인
3. ✅ 최적 키워드 추천
4. ✅ 추천 완료 처리

---

## 📌 개별 스크립트 사용법

| 스크립트 | 설명 | 실행 |
|---------|------|------|
| `app.py` | **웹 UI 실행** | `streamlit run app.py` |
| `scripts/run_workflow.py` | 전체 워크플로우 실행 | `python scripts/run_workflow.py` |
| `src/db/init_db.py` | DB 초기화 (삭제 후 재생성) | `python -m src.db.init_db` |
| `src/scraper.py` | 트렌드 데이터만 수집 | `python src/scraper.py` |
| `src/enricher.py` | 검색량 데이터 보강 | `python src/enricher.py` |
| `src/keyword_recommender.py` | 키워드 추천만 실행 | `python src/keyword_recommender.py` |
| `src/recursion_search.py` | 연관 키워드 재귀 수집 | `python src/recursion_search.py` |
| `src/db/db_checker.py` | DB 상태 확인 | `python src/db/db_checker.py` |
| `src/auto_blogger.py` | Gemini로 블로그 자동 생성 | `python src/auto_blogger.py` |
| `scripts/manual_feeder.py` | 수동 키워드 입력 | `python scripts/manual_feeder.py` |

---

## 🔍 연관 키워드 검색

기존에 수집된 키워드를 기반으로 연관 검색어를 추가 수집하는 기능입니다.

```bash
# 기본 실행 (검색량 5000 이상 키워드 대상)
python src/recursion_search.py

# 옵션 사용
python src/recursion_search.py --max-keywords 10 --max-related 5 --min-vol 5000
```

**옵션 설명:**
- `--max-keywords`: 처리할 최대 키워드 수 (기본값: 10)
- `--max-related`: 키워드당 최대 연관 검색어 수 (기본값: 5)
- `--min-vol`: 최소 검색량 기준 (기본값: 5000)

---

## 🎯 키워드 추천 조건

추천되는 키워드는 다음 조건을 만족합니다:

- ✅ **검색량** ≥ 500
- ✅ **경쟁강도** ≠ 높음
- ✅ **7일 내 미사용** (published_at 기준)

---

## 🗄️ 데이터베이스 스키마

**테이블: `trends`**

| 컬럼 | 타입 | 설명 |
|------|------|------|
| date | TEXT | 트렌드 날짜 (PK) |
| category | TEXT | 카테고리 (PK) |
| keyword | TEXT | 키워드 (PK) |
| rank | INTEGER | 순위 |
| ratio | REAL | 검색 비중 |
| rank_change | INTEGER | 순위 변동 |
| search_vol | INTEGER | 월간 검색량 |
| cpc | INTEGER | 클릭당 비용 |
| competition | TEXT | 경쟁강도 (높음/중간/낮음) |
| published_at | TIMESTAMP | 블로그 작성일시 |

---

## ⚠️ 주의사항

1. **쿠키 만료**: 네이버 쿠키는 주기적으로 만료됩니다. 401 에러 발생 시 `.env`의 `NAVER_COOKIE`를 갱신하세요.

2. **API 키**: 검색량 보강(`enricher.py`) 및 연관 키워드 검색(`recursion_search.py`)을 사용하려면 네이버 검색광고 API 키가 필요합니다.

3. **Rate Limiting**: 과도한 요청은 차단될 수 있습니다. 스크립트에 딜레이가 포함되어 있습니다.

---

## 📦 의존성

```
requests          # HTTP 요청
python-dotenv     # 환경 변수 관리
streamlit         # 웹 UI 프레임워크
pandas            # 데이터 처리
```

---

## 📝 라이센스

Private Project
