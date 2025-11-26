#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블로그 키워드 추천 워크플로우 실행 스크립트

1. 트렌드 데이터 수집 (scraper.py)
2. DB 조회 및 검색량 보강
3. 최적 키워드 추천
4. 추천 키워드 사용 처리 (published_at 업데이트)
"""
import subprocess
import sys
import sqlite3
from datetime import datetime
from pathlib import Path

# 스크립트 경로 설정
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_DIR = PROJECT_ROOT
DB_PATH = SCRIPT_DIR / "data" / "trends.db"


def run_scraper():
    """트렌드 데이터를 수집합니다."""
    print("\n" + "=" * 70)
    print("📡 [1/4] 트렌드 데이터 수집 중...")
    print("=" * 70)
    
    scraper_path = PROJECT_ROOT / "src" / "scraper.py"
    result = subprocess.run(
        [sys.executable, str(scraper_path)],
        cwd=str(SCRIPT_DIR),
        capture_output=True,
        text=True
    )
    
    print(result.stdout)
    if result.stderr:
        print(f"⚠️ Warnings: {result.stderr}")
    
    return result.returncode == 0


def check_db_status():
    """DB 상태를 확인합니다."""
    print("\n" + "=" * 70)
    print("📊 [2/4] DB 상태 확인")
    print("=" * 70)
    
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    c.execute("SELECT COUNT(*) FROM trends")
    total = c.fetchone()[0]
    
    c.execute("SELECT COUNT(DISTINCT date) FROM trends")
    date_count = c.fetchone()[0]
    
    c.execute("SELECT MAX(date) FROM trends")
    latest_date = c.fetchone()[0]
    
    print(f"\n📈 현재 DB 상태:")
    print(f"   - 총 레코드: {total}개")
    print(f"   - 수집 날짜: {date_count}일")
    print(f"   - 최신 데이터: {latest_date}")
    
    conn.close()
    return total > 0


def enrich_if_needed():
    """검색량이 없는 키워드가 있으면 enricher를 실행합니다."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    c.execute("SELECT COUNT(*) FROM trends WHERE search_vol = 0 OR search_vol IS NULL")
    not_enriched = c.fetchone()[0]
    conn.close()
    
    if not_enriched > 0:
        print(f"\n⏳ {not_enriched}개 키워드의 검색량 데이터를 보강합니다...")
        enricher_path = PROJECT_ROOT / "src" / "enricher.py"
        subprocess.run(
            [sys.executable, str(enricher_path)],
            cwd=str(SCRIPT_DIR)
        )


def get_best_keyword():
    """
    가장 작성하기 좋은 키워드를 추천합니다.
    
    조건:
    - search_vol >= 500 (검색량)
    - competition != '높음'
    - 최근 7일 내 미작성 (published_at IS NULL OR published_at < 7일 전)
    """
    print("\n" + "=" * 70)
    print("🎯 [3/4] 최적 키워드 추천")
    print("=" * 70)
    print("조건: 검색량 500↑ / 경쟁강도 ≠ 높음 / 7일 내 미작성")
    print("-" * 70)
    
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    query = """
    SELECT 
        keyword, 
        search_vol, 
        competition, 
        MAX(date) as latest_date,
        MIN(rank) as best_rank
    FROM trends
    WHERE search_vol >= 500
      AND (competition IS NULL OR competition != '높음')
      AND (published_at IS NULL OR published_at < datetime('now', '-7 days'))
    GROUP BY keyword
    ORDER BY search_vol DESC
    LIMIT 10
    """
    
    c.execute(query)
    results = c.fetchall()
    conn.close()
    
    if not results:
        print("\n❌ 조건에 맞는 키워드가 없습니다.")
        print("   - enricher.py를 먼저 실행하여 검색량을 보강해주세요.")
        return None
    
    print(f"\n{'순위':<4} {'키워드':<30} {'검색량':<12} {'경쟁강도':<8} {'트렌드순위':<10}")
    print("-" * 70)
    
    for idx, (keyword, vol, comp, date, rank) in enumerate(results, 1):
        vol_str = f"{vol:,}" if vol else "0"
        comp_str = comp if comp else "-"
        print(f"{idx:<4} {keyword:<30} {vol_str:<12} {comp_str:<8} {rank}위")
    
    print("-" * 70)
    
    # 1위 키워드 반환
    top_keyword = results[0]
    return top_keyword


def mark_keyword_as_recommended(keyword):
    """
    키워드를 추천 완료로 표시합니다.
    published_at 필드를 현재 시간으로 업데이트합니다.
    """
    print("\n" + "=" * 70)
    print("✅ [4/4] 추천 키워드 사용 처리")
    print("=" * 70)
    
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    c.execute("""
        UPDATE trends 
        SET published_at = ? 
        WHERE keyword = ?
    """, (now, keyword))
    
    updated = c.rowcount
    conn.commit()
    conn.close()
    
    print(f"\n📝 '{keyword}' 키워드가 추천 완료 처리되었습니다.")
    print(f"   - 업데이트된 레코드: {updated}개")
    print(f"   - 처리 시간: {now}")


def main():
    print("\n" + "🚀" * 35)
    print("       블로그 키워드 추천 워크플로우")
    print("🚀" * 35)
    
    # 1. 트렌드 수집
    run_scraper()
    
    # 2. DB 상태 확인
    if not check_db_status():
        print("\n❌ DB에 데이터가 없습니다. 스크래퍼 실행을 확인해주세요.")
        return
    
    # 검색량 보강 (필요시)
    enrich_if_needed()
    
    # 3. 최적 키워드 추천
    best_keyword = get_best_keyword()
    
    if not best_keyword:
        return
    
    keyword_name = best_keyword[0]
    keyword_vol = best_keyword[1]
    keyword_comp = best_keyword[2] or "없음"
    
    # 4. 결과 출력 및 추천 처리
    print("\n" + "🏆" * 35)
    print(f"\n   🎉 오늘의 추천 키워드: \"{keyword_name}\"")
    print(f"   📊 검색량: {keyword_vol:,}  |  경쟁강도: {keyword_comp}")
    print("\n" + "🏆" * 35)
    
    # 추천 완료 처리
    mark_keyword_as_recommended(keyword_name)
    
    print("\n✅ 워크플로우 완료!")
    print(f"\n💡 이제 '{keyword_name}' 키워드로 블로그를 작성하세요!")


if __name__ == "__main__":
    main()

