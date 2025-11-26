# 🚀 SCRAPER_WRITE_BLOG 워크플로우

네이버 트렌드 키워드를 수집하고, 최적의 키워드를 선정하여 블로그 글을 자동 생성하는 워크플로우입니다.

---

## 📋 워크플로우 개요

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  1. 키워드 수집  │ ──▶ │  2. DB 상태 확인 │ ──▶ │  3. 키워드 추천  │ ──▶ │  4. 블로그 작성  │
│   scraper.py    │     │  db_checker.py  │     │keyword_recomm...│     │ auto_blogger.py │
└─────────────────┘     └─────────────────┘     └─────────────────┘     └─────────────────┘
```

---

## 🔧 실행 방법

### 방법 1: 단계별 실행 (권장)

각 단계를 순차적으로 실행하며 결과를 확인합니다.

```bash
# Step 1: 트렌드 키워드 수집
python3 scraper.py

# Step 2: DB 상태 확인
python3 db_checker.py

# Step 3: 키워드 추천 (+ 자동 검색량 보강)
python3 keyword_recommender.py

# Step 4: 블로그 글 작성
python3 auto_blogger.py
```

### 방법 2: 원라인 실행

모든 단계를 한 번에 실행합니다.

```bash
python3 scraper.py && python3 db_checker.py && python3 keyword_recommender.py && python3 auto_blogger.py
```

---

## 📂 각 단계별 상세 설명

### Step 1: 키워드 수집 (`scraper.py`)

| 항목 | 내용 |
|------|------|
| **역할** | 네이버 크리에이터 어드바이저에서 트렌드 키워드 수집 |
| **수집 대상** | IT·컴퓨터 카테고리 |
| **수집 기간** | 최근 3일 (설정 변경 가능) |
| **저장 위치** | `trends.db` |

**설정 변경**: `scraper.py`의 `days_to_collect` 값 수정
```python
days_to_collect = 30  # 30일치 수집
```

---

### Step 2: DB 상태 확인 (`db_checker.py`)

| 항목 | 내용 |
|------|------|
| **역할** | 수집된 데이터 현황 확인 |
| **출력 정보** | 총 레코드, 날짜별 현황, 검색량 보강 현황 |

**출력 예시**:
```
📊 DB 상태 확인
📈 전체 통계:
   - 총 레코드: 140개
   - 수집 날짜: 3일
   - 고유 키워드: 81개

🆕 최신 키워드 (2025-11-25):
순위  키워드                         검색량      경쟁강도
1     갤럭시 s26                     218,600     중간
2     모바일 신분증                   208,900     중간
...
```

---

### Step 3: 키워드 추천 (`keyword_recommender.py`)

| 항목 | 내용 |
|------|------|
| **역할** | 블로그 작성에 최적화된 키워드 추천 |
| **자동 보강** | 검색량 미조회 키워드 자동으로 `enricher.py` 호출 |
| **추천 기준** | 검색량 ≥ 500, 경쟁강도 ≠ 높음, 7일 내 미작성 |

**출력 예시**:
```
🎯 블로그 키워드 추천
순위 키워드                         검색량       경쟁강도  최고순위
1    갤럭시 s26                     218,600      중간      1위
2    모바일 신분증                   208,900      중간      2위
...
🏆 추천 키워드: "갤럭시 s26"
```

---

### Step 4: 블로그 작성 (`auto_blogger.py`)

| 항목 | 내용 |
|------|------|
| **역할** | Gemini CLI로 블로그 초안 자동 생성 |
| **키워드 선정** | 검색량 ≥ 1000, 경쟁강도 ≠ 높음, 7일 내 미작성 |
| **출력 파일** | `blog_draft.md` |
| **상태 관리** | 작성 완료 시 `published_at` 업데이트 |

**필수 조건**: `gemini` CLI가 시스템에 설치되어 있어야 합니다.

---

## ⚙️ 환경 설정

### `.env` 파일 필수 항목

```env
# 네이버 로그인 쿠키 (scraper.py용)
NAVER_COOKIE="NID_AUT=xxx; NID_SES=xxx; ..."

# 네이버 검색광고 API (enricher.py용)
NAVER_API_KEY="your_api_key"
NAVER_SECRET_KEY="your_secret_key"
NAVER_CUSTOMER_ID="your_customer_id"
```

### 쿠키 갱신 방법

1. 크롬에서 네이버 로그인
2. https://creator-advisor.naver.com/trend 접속
3. F12 → Network 탭 → 요청 선택 → Headers → Cookie 값 복사
4. `.env` 파일의 `NAVER_COOKIE` 업데이트

---

## 📁 파일 구조

```
blog_keyword_search/
├── scraper.py              # Step 1: 키워드 수집
├── db_checker.py           # Step 2: DB 상태 확인
├── keyword_recommender.py  # Step 3: 키워드 추천
├── auto_blogger.py         # Step 4: 블로그 작성
├── enricher.py             # 검색량/경쟁강도 보강 (Step 3에서 자동 호출)
├── database.py             # DB 유틸리티
├── trends.db               # SQLite 데이터베이스
├── blog_draft.md           # 생성된 블로그 초안
├── .env                    # 환경변수 (쿠키, API 키)
└── SCRAPER_WRITE_BLOG.md   # 이 문서
```

---

## 🔄 자동화 (Optional)

매일 자동으로 실행하려면 cron job을 설정합니다:

```bash
# crontab -e
# 매일 오전 9시에 실행
0 9 * * * cd /home/dongjin/personal_project/blog_keyword_search && python3 scraper.py && python3 keyword_recommender.py && python3 auto_blogger.py >> ~/blog_cron.log 2>&1
```

---

## ❓ 문제 해결

| 증상 | 원인 | 해결 방법 |
|------|------|----------|
| "No keywords found" | 쿠키 만료 또는 당일 데이터 미생성 | `.env`에서 쿠키 갱신 |
| API 400 에러 | 검색광고 API 키 문제 | API 키 확인 |
| "gemini command not found" | Gemini CLI 미설치 | Gemini CLI 설치 |
| 추천 키워드 없음 | 조건에 맞는 키워드 부족 | scraper로 더 많은 날짜 수집 |

