# auto_blogger.py
import sqlite3
import subprocess
import os
from datetime import datetime, timedelta
from pathlib import Path

# --- Config ---
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_NAME = str(PROJECT_ROOT / "data" / "trends.db")
OUTPUT_FILE = str(PROJECT_ROOT / "data" / "blog_draft.md")

def ensure_db_column():
    """Adds published_at column if missing."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    try:
        # Check if 'published_at' column exists
        c.execute("PRAGMA table_info(trends)")
        columns = [info[1] for info in c.fetchall()]
        if 'published_at' not in columns:
            c.execute("ALTER TABLE trends ADD COLUMN published_at TIMESTAMP")
            conn.commit()
            print("Added 'published_at' column to trends table.")
    except sqlite3.OperationalError as e:
        print(f"Error checking/adding column: {e}")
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
        SELECT rowid, keyword, search_vol, competition, published_at
        FROM trends
        WHERE search_vol >= 1000
          AND (competition IS NULL OR competition != '높음')
          AND (published_at IS NULL OR published_at < datetime('now', '-7 days'))
        ORDER BY search_vol DESC
        LIMIT 1
        """
        c.execute(query)
        result = c.fetchone()
        conn.close()
        if result:
            return {'rowid': result[0], 'keyword': result[1], 'search_vol': result[2], 'competition': result[3], 'published_at': result[4]}
        return None
    except Exception as e:
        print(f"DB Error getting best keyword: {e}")
        return None

def mark_as_published(rowid):
    """Updates published_at timestamp."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    try:
        c.execute("UPDATE trends SET published_at = CURRENT_TIMESTAMP WHERE rowid = ?", (rowid,))
        conn.commit()
        print(f"Keyword with rowid {rowid} marked as published.")
    except Exception as e:
        print(f"DB Error marking as published: {e}")
    finally:
        conn.close()

def generate_blog_content(keyword_info):
    """
    Generates blog content using Gemini CLI.
    """
    keyword = keyword_info['keyword']
    # Construct a prompt optimized for Naver Blog style
    prompt = f"""
    You are a professional Korean blog content writer. Using web search results (if accessible) or your extensive knowledge base, write a high-quality, informative, and engaging blog post in Korean based on the provided keyword: "{keyword}".

    **Key Details:**
    - **Keyword:** {keyword}
    - **Search Volume:** {keyword_info['search_vol']}
    - **Competition:** {keyword_info['competition']}

    **[General Instructions]**
    - Create the blog in Korean with a clear and natural writing style (아주 친근하고 편안한 말투로 작성해줘).
    - Divide the blog into three parts: introduction (15%), body (70%), and conclusion (15%).
    - The introduction should include:
      - A compelling title with the provided keywords.
      - An engaging opening that smoothly introduces the topic and keywords.
      - A subtitle summarizing the content of the blog.

    - The body should include:
      - Multiple paragraphs, each with its own subtitle (소제목을 중간에 포함시켜서 본문 내용을 작성해).
      - Subtitles should cover specific points related to the keywords.
      - Include the keywords at least 10 times naturally throughout the body.
      - Provide insights, such as pros and cons, tips, or examples to enhance readability and usefulness.
      - **Strategy:** Search/Retrieve information about the keyword first if needed, then naturally integrate related keywords and content into the body.

    - The conclusion should:
      - Summarize the content naturally.
      - Reiterate the title and keywords without sounding repetitive.
      - Encourage readers to take action or reflect.
      - Add a **Q&A section** for AEO (Answer Engine Optimization).

    **[Additional Instructions]**
    - After the blog post, analyze the text and provide:
      - The five most frequently used words with their counts.
      - The total number of characters in the Korean text.

    **[SEO focused instructions]**
    - Include a meta description (150-160 characters) summarizing the blog engagingly.
    - Distribute the keywords naturally in the title, introduction, subheadings, body, and conclusion.
    - Use LSI (related) keywords naturally in the body to improve SEO performance.
    - Ensure all sentences are clear and concise, and avoid long paragraphs.
    - **Remove links.** Do not include any external URLs. (I will just copy response and paste.)
    - People should not lose interest while reading (사람들이 흥미를 잃지 않도록 작성해).

    **[Format Example]**
    Title: [Insert title with keywords]
    - Subtitle (optional)
      - Introduction
    - Body (with subtitles for each section)
    - Conclusion
    - Q&A
    - Analysis (Word count, etc.)
    """

    print(f"Generating content for keyword: '{keyword}' using Gemini CLI...")
    try:
        # Call Gemini CLI
        # Assuming 'gemini' command is available in the system PATH
        result = subprocess.run(
            ["gemini", "-p", prompt],
            capture_output=True,
            text=True,
            encoding='utf-8',
            check=True # Raise an exception for non-zero exit codes
        )
        if result.returncode == 0:
            return result.stdout
        else:
            print(f"Gemini CLI returned non-zero exit code: {result.returncode}")
            print(f"Stderr: {result.stderr}")
            return None
    except FileNotFoundError:
        print("Error: 'gemini' command not found. Please ensure Gemini CLI is installed and in your system PATH.")
        return None
    except subprocess.CalledProcessError as e:
        print(f"Error calling Gemini CLI: {e}")
        print(f"Stdout: {e.stdout}")
        print(f"Stderr: {e.stderr}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred during Gemini CLI call: {e}")
        return None

def main():
    ensure_db_column() # Ensure published_at column exists

    keyword_info = get_best_keyword()

    if keyword_info:
        print(f"Selected keyword: '{keyword_info['keyword']}' (Vol: {keyword_info['search_vol']}, Comp: {keyword_info['competition']})")
        blog_content = generate_blog_content(keyword_info)

        if blog_content:
            try:
                with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                    f.write(blog_content)
                print(f"Blog draft saved to {OUTPUT_FILE}")
                mark_as_published(keyword_info['rowid'])
            except Exception as e:
                print(f"Error saving blog draft or updating DB: {e}")
        else:
            print("Failed to generate blog content.")
    else:
        print("No suitable keyword found for blogging.")

if __name__ == "__main__":
    main()
