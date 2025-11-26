import sqlite3
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DB_PATH = str(PROJECT_ROOT / "data" / "trends.db")

def get_connection():
    """Establishes a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database with the required schema."""
    schema = """
    CREATE TABLE IF NOT EXISTS trends (
        date TEXT,
        category TEXT,
        keyword TEXT,
        rank INTEGER,
        ratio REAL,
        rank_change INTEGER,
        search_vol INTEGER DEFAULT 0,
        cpc INTEGER DEFAULT 0,
        competition TEXT,
        published_at TIMESTAMP,
        PRIMARY KEY (date, category, keyword)
    );
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(schema)
    conn.commit()
    conn.close()
    print(f"Database initialized at {DB_PATH}")

def insert_sample_data():
    """
    Inserts sample data into the trends table for testing purposes.
    Data is chosen to satisfy auto_blogger.py's criteria.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    sample_data = [
        ('2025-11-20', 'IT·컴퓨터', '아이폰 16 출시일', 1, 0.05, 0, 15000, 1000, '낮음', None),
        ('2025-11-20', 'IT·컴퓨터', '갤럭시 S25 스펙', 2, 0.04, 0, 1200, 800, '중간', None),
        ('2025-11-20', 'IT·컴퓨터', '맥북 에어 M4 루머', 3, 0.03, 0, 2000, 900, '낮음', None),
        ('2025-11-21', 'IT·컴퓨터', '아이폰 16 디자인', 1, 0.06, 0, 18000, 1100, '낮음', None),
        ('2025-11-21', 'IT·컴퓨터', '클라우드 컴퓨팅 트렌드', 2, 0.03, 0, 500, 500, '높음', None), # Will not be picked due to low search_vol
        ('2025-11-21', 'IT·컴퓨터', '인공지능 발전 방향', 3, 0.02, 0, 3000, 1200, '중간', None),
        ('2025-11-22', '상품리뷰', '최신 무선 이어폰 추천', 1, 0.07, 0, 5000, 700, '낮음', None),
        ('2025-11-22', '비즈니스·경제', '금리 인상 영향', 1, 0.08, 0, 1000, 600, '중간', None),
        ('2025-11-22', 'IT·컴퓨터', '아이폰 16 카메라', 4, 0.02, 0, 16000, 1050, '낮음', '2025-11-20 10:00:00') # Published recently, should not be picked
    ]

    query = """
    INSERT OR IGNORE INTO trends 
    (date, category, keyword, rank, ratio, rank_change, search_vol, cpc, competition, published_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    
    try:
        cursor.executemany(query, sample_data)
        conn.commit()
        print(f"Inserted {cursor.rowcount} sample records into trends table.")
    except sqlite3.Error as e:
        print(f"Database error inserting sample data: {e}")
    finally:
        conn.close()

def save_trend(data):
    """
    Saves a list of trend data dictionaries to the database.
    중복 데이터는 자동으로 건너뜁니다 (PRIMARY KEY: date, category, keyword).
    
    Args:
        data (list): List of dictionaries containing trend data.
                     Each dict must have: date, category, keyword, rank, ratio, rank_change
    
    Returns:
        tuple: (새로 저장된 개수, 중복된 개수)
    """
    if not data:
        return 0, 0

    conn = get_connection()
    cursor = conn.cursor()
    
    # 중복 체크를 위한 쿼리
    check_query = """
    SELECT COUNT(*) FROM trends 
    WHERE date = ? AND category = ? AND keyword = ?
    """
    
    # 저장 쿼리
    insert_query = """
    INSERT OR IGNORE INTO trends (date, category, keyword, rank, ratio, rank_change)
    VALUES (?, ?, ?, ?, ?, ?)
    """
    
    # Prepare list of tuples for executemany
    rows = []
    duplicates = 0
    
    for item in data:
        date = item['date']
        category = item['category']
        keyword = item['keyword']
        
        # 중복 체크
        cursor.execute(check_query, (date, category, keyword))
        if cursor.fetchone()[0] > 0:
            duplicates += 1
            continue
        
        rows.append((
            date,
            category,
            keyword,
            item['rank'],
            item['ratio'],
            item['rank_change']
        ))
    
    # 새 데이터만 저장
    new_count = 0
    if rows:
        try:
            cursor.executemany(insert_query, rows)
            new_count = cursor.rowcount
            conn.commit()
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            conn.rollback()
    
    conn.close()
    
    if new_count > 0 or duplicates > 0:
        print(f"저장 완료: 새 데이터 {new_count}개, 중복 건너뜀 {duplicates}개")
    
    return new_count, duplicates
