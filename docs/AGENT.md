# 🤖 AGENT.md - AI Agent Context & Handoff Document

This document serves as the primary context file for AI agents working on the `blog_keyword_search` project. It tracks the project's purpose, architecture, current status, and known issues to ensure seamless collaboration and continuity.

---

## 1. 📋 Project Overview
**Goal**: Automate the collection of trend keywords from Naver Creator Advisor ("IT·컴퓨터" category), store them in a local database, and enrich them with actual search volume and competition intensity data using the Naver Search Advisor API.

**Key Features**:
1.  **Trend Scraper**: Reverse-engineered API scraper to fetch daily trend rankings.
2.  **Data Enricher**: Fetches real search volume (PC/Mobile) and ad competition intensity.
3.  **Recursion Search**: Expands keyword pool by fetching related keywords recursively.
4.  **Data-driven Auto Blogger**: Selects high-potential keywords and drafts blog posts using Gemini CLI.
5.  **Web UI**: Streamlit-based user interface for easy workflow management.
6.  **Database**: SQLite storage for historical trend analysis and state management.

## 2. 🛠 Tech Stack & Environment
*   **Language**: Python 3.x
*   **Database**: SQLite (`trends.db`)
*   **Libraries**:
    *   `requests`: HTTP client for API calls.
    *   `python-dotenv`: Environment variable management (`.env`).
    *   `streamlit`: Web UI framework.
    *   `pandas`: Data manipulation and analysis.
*   **APIs Used**:
    *   **Target 1 (Scraping)**: Naver Creator Advisor API (Requires `NAVER_COOKIE`)
    *   **Target 2 (Enrichment/Related)**: Naver Search Advisor API (Requires `NAVER_API_KEY`, `NAVER_SECRET_KEY`, `NAVER_CUSTOMER_ID`)
    *   **Target 3 (Blogging)**: Gemini CLI (invoked via `subprocess`)

## 3. 📂 Project Structure & Files

### Core Application
*   **`app.py`**: ⭐ **Main entry point** - Streamlit web UI for all operations.
*   **`src/scraper.py`**: Fetches daily trend keywords and stores them.
    *   Supports CLI options: `--days`, `--delay-min`, `--delay-max`
*   **`src/enricher.py`**: Enriches collected keywords with search volume and competition data.
    *   Fix: Strips spaces from keywords in API requests to avoid HTTP 400 errors.
*   **`src/recursion_search.py`**: Fetches related keywords for existing high-volume keywords.
    *   Supports CLI options: `--max-keywords`, `--max-related`, `--min-vol`
*   **`src/keyword_recommender.py`**: Recommends best keywords based on search volume and competition.
*   **`src/auto_blogger.py`**: Generates blog content using Gemini CLI and updates `published_at` timestamp.

### Database Module (`src/db/`)
*   **`database.py`**: Handles DB connection and schema initialization.
*   **`init_db.py`**: Database initialization script.
*   **`db_checker.py`**: Database status verification utility.

### Scripts (`scripts/`)
*   **`run_workflow.py`**: Executes full workflow (scrape → check → recommend → mark).
*   **`manual_feeder.py`**: Manual keyword input utility.

### Configuration
*   **`.env`**: Stores `NAVER_COOKIE`, `NAVER_API_KEY`, `NAVER_SECRET_KEY`, `NAVER_CUSTOMER_ID`.
*   **`requirements.txt`**: Python dependencies.

### Data Files (`data/`)
*   **`trends.db`**: SQLite database file.
*   **`keywords.json`**: Manual keyword input file.
*   **`blog_draft.md`**: Generated blog content output.

### Documentation (`docs/`)
*   **`Spec.md`**: Detailed technical specification.
*   **`Task.md`**: Project task checklist.
*   **`AGENT.md`**: This document.
*   **`MANUAL_GUIDE.md`**: User manual.
*   **`SCRAPER_WRITE_BLOG.md`**: Scraper and blog writing guide.

## 4. ✅ Current Status (As of Nov 26, 2025)

### Completed Tasks
1.  **Project Initialization**: Initial setup, dependencies, `.env` configured.
2.  **Database Setup**: `trends.db` created, `trends` table with all required columns.
3.  **Scraper Implementation**: `scraper.py` created with CLI options for flexible data collection.
4.  **Enricher Implementation**: `enricher.py` with keyword space handling fix.
5.  **Auto Blogger Implementation**: `auto_blogger.py` for Gemini-based content generation.
6.  **Recursion Search**: `recursion_search.py` for related keyword expansion.
7.  **Web UI**: `app.py` with Streamlit for user-friendly interface.
8.  **Documentation**: Updated README.md, Spec.md, Task.md, AGENT.md.

### Web UI Features (app.py)
| Tab | Description |
|-----|-------------|
| 워크플로우 실행 | Execute full workflow (scrape → recommend) |
| 빠른 데이터 수집 | Quick scraping with custom day/delay settings |
| DB 데이터 조회 | Query and export collected data as CSV |
| 연관 키워드 검색 | Select keywords and fetch related keywords |

### Sidebar Features
- Environment variable editing (NAVER_COOKIE)
- Database statistics display
- DB reset options (data only / full reset)

## 5. 📝 Troubleshooting Log
| Issue | Description | Solution |
| :--- | :--- | :--- |
| **Auth Failure** | `scraper.py` failed initially due to missing `NAVER_COOKIE`. | User updated `.env`. |
| **Env Overwrite** | `.env` was accidentally overwritten, losing `NAVER_COOKIE`. | Restored `NAVER_COOKIE` and appended new API keys correctly. |
| **API 400 Error** | `enricher.py` failed for keywords with spaces (e.g., "갤럭시 s26"). | Modified `enricher.py` to remove spaces (`keyword.replace(" ", "")`) in `hintKeywords` parameter for API calls. |
| **Doc Structure** | Implementation details mixed with task list in `Task.md`. | Restructured documentation into `Spec.md` (details) and `Task.md` (checklist). |

## 6. 🚀 Running the Application

### Option 1: Web UI (Recommended)
```bash
streamlit run app.py
```
Then open `http://localhost:8501` in your browser.

### Option 2: CLI Workflow
```bash
python scripts/run_workflow.py
```

### Option 3: Individual Scripts
```bash
# Scrape trends (10 days, fast)
python src/scraper.py --days 10 --delay-min 0.5 --delay-max 1.0

# Enrich with search volume
python src/enricher.py

# Fetch related keywords
python src/recursion_search.py --max-keywords 10 --max-related 5 --min-vol 5000

# Generate blog post
python src/auto_blogger.py
```

## 7. 🎯 Next Steps
*   Full scale data collection (365 days).
*   Scheduling for daily automation (cron/systemd).
*   Enhanced error handling and logging.
*   Category selection feature in Web UI.

---
*Last Updated: November 26, 2025*
