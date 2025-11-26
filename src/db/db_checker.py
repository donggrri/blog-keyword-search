# db_checker.py
"""
DB 상태를 확인하고 최근 수집된 키워드를 보여주는 스크립트
"""
import sqlite3
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DB_NAME = str(PROJECT_ROOT / "data" / "trends.db")

def check_db_status():
    """DB 전체 상태를 출력합니다."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    print("=" * 60)
    print("📊 DB 상태 확인")
    print("=" * 60)
    
    # 1. 전체 통계
    c.execute("SELECT COUNT(*) FROM trends")
    total = c.fetchone()[0]
    
    c.execute("SELECT COUNT(DISTINCT date) FROM trends")
    date_count = c.fetchone()[0]
    
    c.execute("SELECT COUNT(DISTINCT keyword) FROM trends")
    keyword_count = c.fetchone()[0]
    
    print(f"\n📈 전체 통계:")
    print(f"   - 총 레코드: {total}개")
    print(f"   - 수집 날짜: {date_count}일")
    print(f"   - 고유 키워드: {keyword_count}개")
    
    # 2. 날짜별 수집 현황
    print(f"\n📅 날짜별 수집 현황:")
    c.execute("""
        SELECT date, COUNT(*) as cnt 
        FROM trends 
        GROUP BY date 
        ORDER BY date DESC 
        LIMIT 7
    """)
    for row in c.fetchall():
        print(f"   - {row[0]}: {row[1]}개 키워드")
    
    # 3. 검색량 보강 현황
    c.execute("SELECT COUNT(*) FROM trends WHERE search_vol > 0")
    enriched = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM trends WHERE search_vol = 0 OR search_vol IS NULL")
    not_enriched = c.fetchone()[0]
    
    print(f"\n🔍 검색량 보강 현황:")
    print(f"   - 보강됨: {enriched}개")
    print(f"   - 미보강: {not_enriched}개")
    
    conn.close()
    print("\n" + "=" * 60)

def show_recent_keywords(limit=20):
    """가장 최근 수집된 키워드를 보여줍니다."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # 가장 최근 날짜 확인
    c.execute("SELECT MAX(date) FROM trends")
    latest_date = c.fetchone()[0]
    
    if not latest_date:
        print("❌ 수집된 데이터가 없습니다.")
        conn.close()
        return
    
    print(f"\n🆕 최신 키워드 ({latest_date}):")
    print("-" * 60)
    print(f"{'순위':<5} {'키워드':<30} {'검색량':<10} {'경쟁강도':<8}")
    print("-" * 60)
    
    c.execute("""
        SELECT rank, keyword, search_vol, competition 
        FROM trends 
        WHERE date = ? 
        ORDER BY rank 
        LIMIT ?
    """, (latest_date, limit))
    
    for row in c.fetchall():
        rank, keyword, vol, comp = row
        vol_str = f"{vol:,}" if vol and vol > 0 else "미조회"
        comp_str = comp if comp else "-"
        print(f"{rank:<5} {keyword:<30} {vol_str:<10} {comp_str:<8}")
    
    conn.close()

def main():
    check_db_status()
    show_recent_keywords()

if __name__ == "__main__":
    main()

