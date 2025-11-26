# 📐 Project Specification: Naver Blog Trend Automation

This document details the technical specifications, logic flow, and implementation guides for the project components.

---

## 1. 🏗 Architecture Overview

The system consists of three main modules designed to run sequentially:

1.  **Scraper (`scraper.py`)**: Collects raw trend keywords from Naver Creator Advisor.
2.  **Enricher (`enricher.py`)**: Adds search volume and competition data via Naver Search Ad API.
3.  **Auto Blogger (`auto_blogger.py`)**: Selects the best keyword and generates a blog post draft using Gemini CLI.

**Database**: SQLite (`trends.db`) serves as the central data store.

---

## 2. 💾 Database Schema (`trends.db`)

**Table**: `trends`

| Column | Type | Description |
| :--- | :--- | :--- |
| `date` | TEXT | Collection date (YYYY-MM-DD) |
| `category` | TEXT | Category name (e.g., IT·컴퓨터) |
| `keyword` | TEXT | Trend keyword |
| `rank` | INTEGER | Rank on the collection date |
| `ratio` | REAL | Search ratio |
| `rank_change`| INTEGER | Rank change from previous day |
| `search_vol` | INTEGER | Monthly search volume (PC + Mobile) |
| `competition`| TEXT | Competition intensity (High, Mid, Low) |
| `cpc` | INTEGER | Estimated Bid Price |
| `published_at`| TIMESTAMP | Last blog post generation timestamp |

*   **PK**: (`date`, `category`, `keyword`)

---

## 3. 🧩 Module Specifications

### A. Scraper (`scraper.py`)
*   **Source**: `https://creator-advisor.naver.com/api/v6/trend/category`
*   **Auth**: Uses `NAVER_COOKIE` from `.env`.
*   **Logic**: 
    *   Iterate backwards from today.
    *   Fetch JSON data -> Parse -> Insert into DB (`INSERT OR IGNORE`).
    *   Random delay (1.5s - 3.5s) to avoid blocking.

### B. Enricher (`enricher.py`)
*   **Source**: Naver Search Advisor API (`GET /keywordstool`).
*   **Auth**: Uses `NAVER_API_KEY`, `NAVER_SECRET_KEY`, `NAVER_CUSTOMER_ID`.
*   **Logic**:
    1.  Select keywords where `search_vol = 0`.
    2.  Call API with `hintKeywords`. **Important**: Strip spaces from keyword to avoid HTTP 400 errors.
    3.  Match exact keyword in response.
    4.  Update `trends` table with `search_vol`, `competition`, `cpc`.

### C. Auto Blogger (`auto_blogger.py`)
*   **Goal**: Generate a blog post draft for a high-potential keyword.
*   **Selection Logic**:
    *   `search_vol >= 1000` (Significant traffic)
    *   `competition != '높음'` (Low entry barrier)
    *   **Re-use Policy**: Include keywords if `published_at IS NULL` OR `published_at < 7 days ago`.
    *   Sort by `search_vol` DESC, Limit 1.
*   **Generation**:
    *   Construct a prompt optimized for Naver Blog style (polite tone, emojis, markdown).
    *   Invoke `gemini -p "PROMPT"` via `subprocess`.
    *   Save output to `blog_draft.md`.
    *   Update `published_at` in DB.

---

## 4. 💻 Reference Implementation: Auto Blogger

```python
import sqlite3
import subprocess
import os
from datetime import datetime, timedelta

# --- Config ---
DB_NAME = "trends.db"
OUTPUT_FILE = "blog_draft.md"

def ensure_db_column():
    """Adds published_at column if missing."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    try:
        c.execute("ALTER TABLE trends ADD COLUMN published_at TIMESTAMP")
        conn.commit()
    except sqlite3.OperationalError:
        pass
    finally:
        conn.close()

def get_best_keyword():
    """
    Selects best keyword: High Vol, Not High Comp, Not posted recently (7 days).
    """
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    try:
        query = """
        SELECT rowid, keyword, search_vol, competition 
        FROM trends 
        WHERE search_vol >= 1000 
          AND competition != '높음'
          AND (published_at IS NULL OR published_at < datetime('now', '-7 days'))
        ORDER BY search_vol DESC
        LIMIT 1
        """
        c.execute(query)
        result = c.fetchone()
        conn.close()
        if result:
            return {'rowid': result[0], 'keyword': result[1], 'vol': result[2], 'comp': result[3]}
        return None
    except Exception as e:
        print(f"DB Error: {e}")
        return None

def mark_as_published(rowid):
    """Updates published_at timestamp."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE trends SET published_at = CURRENT_TIMESTAMP WHERE rowid = ?", (rowid,))
    conn.commit()
    conn.close()

def generate_blog_content(keyword_info):
    keyword = keyword_info['keyword']
    prompt = f"..." # (Prompt details as defined in previous conversations)
    
    # Call Gemini CLI
    result = subprocess.run(["gemini", "-p", prompt], capture_output=True, text=True, encoding='utf-8')
    if result.returncode == 0:
        return result.stdout
    return None

# ... (Main execution logic)
```
