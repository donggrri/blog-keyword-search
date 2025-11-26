# 📋 Project Task List

This document tracks the progress of the Naver Blog Trend Automation project.
Refer to `Spec.md` for detailed implementation guidelines.

## 1. 🏁 Initialization & Setup
- [x] **Project Init**: Set up Python environment and directory structure.
- [x] **Dependencies**: Create `requirements.txt` and install (`requests`, `python-dotenv`, `streamlit`, `pandas`).
- [x] **Configuration**: Create `.env` file (Cookie & API Keys).

## 2. 🕷️ Module: Scraper (`scraper.py`)
- [x] **Database Setup**: Initialize `trends.db` schema.
- [x] **API Integration**: Implement Naver Creator Advisor API logic.
- [x] **Data Persistence**: Save trend data to SQLite.
- [x] **Verification**: Verify data collection (Tested with 3-day range).
- [x] **CLI Options**: Add command-line arguments for days, delay settings.

## 3. 💎 Module: Enricher (`enricher.py`)
- [x] **DB Update**: Add `search_vol`, `competition` columns (Schema migration).
- [x] **API Integration**: Implement Naver Search Advisor API logic.
- [x] **Bug Fix**: Handle "Space in Keyword" causing HTTP 400 errors.
- [x] **Verification**: Verify data enrichment (Volume & Competition updated).

## 4. ✍️ Module: Auto Blogger (`auto_blogger.py`)
- [x] **DB Migration**: Add `published_at` column to `trends` table.
- [x] **Keyword Selection**: Implement logic to pick best keyword (Vol >= 1000, Comp != High, Recycle > 7 days).
- [x] **Content Generation**: Integrate with Gemini CLI using `subprocess`.
- [x] **State Management**: Implement `published_at` update logic.
- [x] **Verification**: Generate a sample blog post (`blog_draft.md`).

## 5. 🔍 Module: Recursion Search (`recursion_search.py`) ✨ NEW
- [x] **Implementation**: Fetch related keywords from Naver Search Advisor API.
- [x] **DB Integration**: Save related keywords to trends table.
- [x] **CLI Options**: Add command-line arguments for max-keywords, max-related, min-vol.
- [x] **Duplicate Check**: Skip already existing keywords.

## 6. 🖥️ Module: Web UI (`app.py`) ✨ NEW
- [x] **Streamlit Setup**: Create web-based user interface.
- [x] **Workflow Tab**: Execute full workflow from UI.
- [x] **Fast Scraping Tab**: Quick data collection with custom settings.
- [x] **DB Query Tab**: View and export collected data.
- [x] **Related Keywords Tab**: Interactive keyword selection for related search.
- [x] **Sidebar Settings**: Environment variable management.
- [x] **DB Management**: Database reset and initialization from UI.

## 7. 🚀 Final Polish & Automation
- [ ] **Full Scale Run**: Change scraper to collect 365 days of data.
- [ ] **Scheduling**: (Optional) Setup Cron job or shell script for daily execution.
- [ ] **Error Handling**: Improve error handling and logging.

## 8. 🌐 Online Service & Monetization (Next Steps)
- [ ] **DB Migration**: Migrate from SQLite to PostgreSQL (Supabase) for persistent storage.
- [ ] **User Auth**: Implement user authentication for multi-user support.
- [ ] **Automation**: Setup GitHub Actions (Cron job) for 24/7 keyword mining.
- [ ] **Monetization**: Implement Ad placeholder and Donation widget.
- [ ] **Deployment**: Configure for Streamlit Cloud (requirements.txt, secrets management).

---
*Last Updated: November 26, 2025*
