# keyword_recommender.py
"""
수집된 키워드 중 블로그 작성에 적합한 키워드를 추천하는 스크립트
- 검색량이 높고
- 경쟁강도가 낮은
- 최근 7일 내 작성하지 않은 키워드
"""
import sqlite3
from pathlib import Path
import sys

# 프로젝트 루트를 sys.path에 추가
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.enricher import run_enricher

DB_NAME = str(PROJECT_ROOT / "data" / "trends.db")

def enrich_if_needed():
    """검색량이 없는 키워드가 있으면 enricher를 실행합니다."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    c.execute("SELECT COUNT(*) FROM trends WHERE search_vol = 0 OR search_vol IS NULL")
    not_enriched = c.fetchone()[0]
    conn.close()
    
    if not_enriched > 0:
        print(f"⏳ {not_enriched}개 키워드의 검색량 데이터를 보강합니다...")
        run_enricher()
        print()

def get_recommended_keywords(top_n=10, min_vol=500):
    """
    블로그 작성에 적합한 키워드를 추천합니다.
    
    조건:
    - search_vol >= min_vol (기본 500)
    - competition != '높음'
    - 최근 7일 내 미작성 (published_at IS NULL OR published_at < 7일 전)
    """
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    query = """
    SELECT 
        keyword, 
        search_vol, 
        competition, 
        MAX(date) as latest_date,
        MIN(rank) as best_rank
    FROM trends
    WHERE search_vol >= ?
      AND (competition IS NULL OR competition != '높음')
      AND (published_at IS NULL OR published_at < datetime('now', '-7 days'))
    GROUP BY keyword
    ORDER BY search_vol DESC
    LIMIT ?
    """
    
    c.execute(query, (min_vol, top_n))
    results = c.fetchall()
    conn.close()
    
    return results

def display_recommendations():
    """추천 키워드를 화면에 출력합니다."""
    print("=" * 70)
    print("🎯 블로그 키워드 추천")
    print("=" * 70)
    print("조건: 검색량 500↑ / 경쟁강도 ≠ 높음 / 7일 내 미작성")
    print("-" * 70)
    
    keywords = get_recommended_keywords(top_n=10, min_vol=500)
    
    if not keywords:
        print("\n❌ 조건에 맞는 키워드가 없습니다.")
        print("   - enricher.py를 먼저 실행하여 검색량을 보강해주세요.")
        print("   - 또는 scraper.py로 더 많은 키워드를 수집해주세요.")
        return None
    
    print(f"\n{'순위':<4} {'키워드':<30} {'검색량':<12} {'경쟁강도':<8} {'최고순위':<8}")
    print("-" * 70)
    
    for idx, (keyword, vol, comp, date, rank) in enumerate(keywords, 1):
        vol_str = f"{vol:,}"
        comp_str = comp if comp else "-"
        print(f"{idx:<4} {keyword:<30} {vol_str:<12} {comp_str:<8} {rank}위")
    
    print("-" * 70)
    
    # 1위 키워드 반환
    top_keyword = keywords[0] if keywords else None
    if top_keyword:
        print(f"\n🏆 추천 키워드: \"{top_keyword[0]}\"")
        print(f"   검색량: {top_keyword[1]:,} | 경쟁강도: {top_keyword[2] or '없음'}")
    
    return top_keyword

def main():
    # 1. 필요시 검색량 보강
    enrich_if_needed()
    
    # 2. 키워드 추천
    display_recommendations()

if __name__ == "__main__":
    main()

