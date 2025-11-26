# 📋 Project Task List

This document tracks the progress of the Naver Blog Trend Automation project.
Refer to `Spec.md` for detailed implementation guidelines.

## 1. 🏁 Initialization & Setup
- [x] **Project Init**: Set up Python environment and directory structure.
- [x] **Dependencies**: Create `requirements.txt` and install (`requests`, `python-dotenv`).
- [x] **Configuration**: Create `.env` file (Cookie & API Keys).

## 2. 🕷️ Module: Scraper (`scraper.py`)
- [x] **Database Setup**: Initialize `trends.db` schema.
- [x] **API Integration**: Implement Naver Creator Advisor API logic.
- [x] **Data Persistence**: Save trend data to SQLite.
- [x] **Verification**: Verify data collection (Tested with 3-day range).

## 3. 💎 Module: Enricher (`enricher.py`)
- [x] **DB Update**: Add `search_vol`, `competition` columns (Schema migration).
- [x] **API Integration**: Implement Naver Search Advisor API logic.
- [x] **Bug Fix**: Handle "Space in Keyword" causing HTTP 400 errors.
- [x] **Verification**: Verify data enrichment (Volume & Competition updated).

## 4. ✍️ Module: Auto Blogger (`auto_blogger.py`)
- [ ] **DB Migration**: Add `published_at` column to `trends` table.
- [ ] **Keyword Selection**: Implement logic to pick best keyword (Vol >= 1000, Comp != High, Recycle > 7 days).
- [ ] **Content Generation**: Integrate with Gemini CLI using `subprocess`.
- [ ] **State Management**: Implement `published_at` update logic.
- [ ] **Verification**: Generate a sample blog post (`blog_draft.md`).

## 5. 🚀 Final Polish & Automation
- [ ] **Full Scale Run**: Change scraper to collect 365 days of data.
- [ ] **Scheduling**: (Optional) Setup Cron job or shell script for daily execution.