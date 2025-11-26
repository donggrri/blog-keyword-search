# 🚀 Blog Keyword Search - Manual Execution Guide

네이버 크리에이터 어드바이저의 자동 수집(Scraping)이 보안상 어려울 때, **키워드 데이터(JSON)를 직접 입력**하여 블로그 글을 자동 생성하는 가이드입니다.

## 1. 프로세스 개요

전체 과정은 **입력 -> 보강 -> 생성**의 3단계로 이루어집니다.

1.  **수동 입력 (`manual_feeder.py`):** 사용자가 제공한 JSON 데이터를 DB에 저장합니다.
2.  **데이터 보강 (`enricher.py`):** 저장된 키워드의 검색량과 경쟁강도를 네이버 API로 조회합니다.
3.  **글 작성 (`auto_blogger.py`):** 가장 좋은 키워드를 선정하여 Gemini AI로 초안을 작성합니다.

---

## 2. 실행 방법

터미널에서 아래 명령어를 순서대로 실행하세요.

### Step 0: 준비 (데이터 파일 생성)
`keywords.json` 파일에 수집하고 싶은 트렌드 데이터를 저장합니다. (이미 생성되어 있습니다.)
형식은 다음과 같아야 합니다:
```json
{
    "category": "IT·컴퓨터",
    "queryList": [
        { "query": "키워드1", "rank": 1, ... },
        { "query": "키워드2", "rank": 2, ... }
    ]
}
```

### Step 1: 데이터베이스 초기화 및 입력
기존 데이터를 지우고 새 JSON 데이터를 입력합니다.

```bash
# DB 초기화 (필요시)
rm trends.db
python3 -c "import database; database.init_db()"

# JSON 데이터 입력
python3 manual_feeder.py
```

### Step 2: 데이터 보강 (검색량/경쟁강도 조회)
입력된 키워드의 실제 검색량과 경쟁 정도를 파악합니다.

```bash
python3 enricher.py
```

### Step 3: 블로그 글 자동 생성
보강된 데이터 중 **검색량이 많고 경쟁이 적은** 최적의 키워드를 골라 글을 씁니다.

```bash
python3 auto_blogger.py
```

---

## 3. 결과 확인

*   **생성된 글:** `blog_draft.md` 파일을 열어보세요.
*   **데이터 확인:** `sqlite3 trends.db` 명령어로 DB 내용을 직접 확인할 수 있습니다.
