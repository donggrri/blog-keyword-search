# 🤖 AGENT.md - AI Agent Context & Handoff Document

This document serves as the primary context file for AI agents working on the `blog_keyword_search` project. It tracks the project's purpose, architecture, current status, and known issues to ensure seamless collaboration and continuity.

---

## 1. 📋 Project Overview
**Goal**: Automate the collection of trend keywords from Naver Creator Advisor ("IT·컴퓨터" category), store them in a local database, and enrich them with actual search volume and competition intensity data using the Naver Search Advisor API.

**Key Features**:
1.  **Trend Scraper**: Reverse-engineered API scraper to fetch daily trend rankings.
2.  **Data Enricher**: Fetches real search volume (PC/Mobile) and ad competition intensity.
3.  **Data-driven Auto Blogger**: Selects high-potential keywords and drafts blog posts using Gemini CLI.
4.  **Database**: SQLite storage for historical trend analysis and state management.

## 2. 🛠 Tech Stack & Environment
*   **Language**: Python 3.x
*   **Database**: SQLite (`trends.db`)
*   **Libraries**:
    *   `requests`: HTTP client for API calls.
    *   `python-dotenv`: Environment variable management (`.env`).
*   **APIs Used**:
    *   **Target 1 (Scraping)**: Naver Creator Advisor API (Requires `NAVER_COOKIE`)
    *   **Target 2 (Enrichment)**: Naver Search Advisor API (Requires `NAVER_API_KEY`, `NAVER_SECRET_KEY`, `NAVER_CUSTOMER_ID`)
    *   **Target 3 (Blogging)**: Gemini CLI (invoked via `subprocess`)

## 3. 📂 Project Structure & Files
*   **`scraper.py`**: Fetches daily trend keywords and stores them.
    *   **Config**: `days_to_collect` set to **3 days** for testing.
*   **`enricher.py`**: Enriches collected keywords with search volume and competition data.
    *   **Fix**: Strips spaces from keywords in API requests to avoid HTTP 400 errors.
*   **`auto_blogger.py` (Planned)**: Selects keywords based on criteria, generates blog content using Gemini CLI, and updates `published_at` timestamp.
*   **`database.py`**: Handles DB connection and schema initialization/migration (e.g., `published_at` column).
*   **`.env`**: Stores `NAVER_COOKIE`, `NAVER_API_KEY`, `NAVER_SECRET_KEY`, `NAVER_CUSTOMER_ID`.
*   **`README.md`**: Initial project specification.
*   **`Spec.md` (NEW)**: **Detailed technical specification** for all modules and database schema.
*   **`Task.md` (RESTRUCTURED)**: **Concise checklist** for tracking project progress.
*   **`AGENT.md`**: This document.
*   **`requirements.txt`**: Python dependencies.
*   **`trends.db`**: SQLite database file.
*   **`blog_draft.md`**: Output file for generated blog content.

## 4. ✅ Current Status (As of Nov 25, 2025)
### Completed Tasks
1.  **Project Initialization**: Initial setup, dependencies, `.env` configured.
2.  **Database Setup**: `trends.db` created, `trends` table with `search_vol`, `competition`, `cpc` columns. `published_at` column added for `auto_blogger`.
3.  **Scraper Implementation**: `scraper.py` created, collected initial trend data.
4.  **Enricher Implementation**: `enricher.py` created, successfully enriched keywords with search volume and competition.
5.  **Documentation Restructure**: Created `Spec.md` for detailed specifications and `Task.md` for a simplified task checklist.

### Verified Results
*   **Scraping**: 3 days of data collected and saved.
*   **Enrichment**: Keywords (e.g., "갤럭시 s26", "모바일 신분증") successfully updated with search volume and competition.

## 5. 📝 Troubleshooting Log
| Issue | Description | Solution |
| :--- | :--- | :--- |
| **Auth Failure** | `scraper.py` failed initially due to missing `NAVER_COOKIE`. | User updated `.env`. |
| **Env Overwrite** | `.env` was accidentally overwritten, losing `NAVER_COOKIE`. | Restored `NAVER_COOKIE` and appended new API keys correctly. |
| **API 400 Error** | `enricher.py` failed for keywords with spaces (e.g., "갤럭시 s26"). | Modified `enricher.py` to remove spaces (`keyword.replace(" ", "")`) in `hintKeywords` parameter for API calls. |
| **Doc Structure** | Implementation details mixed with task list in `Task.md`. | Restructured documentation into `Spec.md` (details) and `Task.md` (checklist). |

## 6. 🚀 Next Steps (from `Task.md`)
*   Implement `auto_blogger.py` (DB migration, keyword selection, content generation, state management).
*   Verify `auto_blogger.py`.
*   Full scale run (`scraper.py` 365 days).
*   Scheduling for automation.

---
*Last Updated: November 25, 2025*