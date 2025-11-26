#!/usr/bin/env python3
"""
trends.db 데이터베이스 초기화 스크립트

실행 시 기존 DB를 삭제하고 새로운 빈 DB를 생성합니다.
"""
import os
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DB_PATH = PROJECT_ROOT / "data" / "trends.db"


def init_database():
    """데이터베이스를 초기화합니다."""
    
    # data 폴더가 없으면 생성
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    # 기존 DB 파일이 있으면 삭제
    if DB_PATH.exists():
        print(f"⚠️  기존 데이터베이스 발견: {DB_PATH}")
        confirm = input("정말 삭제하시겠습니까? (y/N): ").strip().lower()
        if confirm != 'y':
            print("❌ 초기화가 취소되었습니다.")
            return False
        
        os.remove(DB_PATH)
        print(f"🗑️  기존 데이터베이스 삭제됨")
    
    # 새 DB 생성 및 스키마 적용
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    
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
    
    CREATE INDEX IF NOT EXISTS idx_keyword ON trends(keyword);
    CREATE INDEX IF NOT EXISTS idx_date ON trends(date);
    CREATE INDEX IF NOT EXISTS idx_search_vol ON trends(search_vol);
    """
    
    cursor.executescript(schema)
    conn.commit()
    conn.close()
    
    print(f"\n✅ 데이터베이스 초기화 완료!")
    print(f"   📁 위치: {DB_PATH}")
    print(f"\n📋 테이블 스키마:")
    print("   - date: 트렌드 날짜")
    print("   - category: 카테고리 (IT·컴퓨터 등)")
    print("   - keyword: 키워드")
    print("   - rank: 순위")
    print("   - ratio: 비율")
    print("   - rank_change: 순위 변동")
    print("   - search_vol: 월간 검색량")
    print("   - cpc: 클릭당 비용")
    print("   - competition: 경쟁강도 (높음/중간/낮음)")
    print("   - published_at: 블로그 작성일시")
    
    return True


def force_init():
    """확인 없이 강제 초기화 (CI/CD용)"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    if DB_PATH.exists():
        os.remove(DB_PATH)
    
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    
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
    
    CREATE INDEX IF NOT EXISTS idx_keyword ON trends(keyword);
    CREATE INDEX IF NOT EXISTS idx_date ON trends(date);
    CREATE INDEX IF NOT EXISTS idx_search_vol ON trends(search_vol);
    """
    
    cursor.executescript(schema)
    conn.commit()
    conn.close()
    
    print(f"✅ 데이터베이스 강제 초기화 완료: {DB_PATH}")
    return True


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--force":
        force_init()
    else:
        init_database()

