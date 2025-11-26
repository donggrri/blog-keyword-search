# -*- coding: utf-8 -*-
import os
import time
import hmac
import hashlib
import base64
import requests
import sqlite3
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()
API_KEY = os.getenv("NAVER_API_KEY")
SECRET_KEY = os.getenv("NAVER_SECRET_KEY")
CUSTOMER_ID = os.getenv("NAVER_CUSTOMER_ID")

# Check if keys are present
if not all([API_KEY, SECRET_KEY, CUSTOMER_ID]):
    print("Warning: One or more Naver API keys are missing in .env file.")
    print("Please set NAVER_API_KEY, NAVER_SECRET_KEY, and NAVER_CUSTOMER_ID.")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_NAME = os.path.join(PROJECT_ROOT, "data", "trends.db")
BASE_URL = 'https://api.naver.com'

class Signature:
    @staticmethod
    def generate(timestamp, method, uri, secret_key):
        secret_key = secret_key or ""
        message = "{}.{}.{}".format(timestamp, method, uri)
        hash = hmac.new(bytes(secret_key, "utf-8"), bytes(message, "utf-8"), hashlib.sha256)
        return base64.b64encode(hash.digest())

def get_header(method, uri):
    timestamp = str(round(time.time() * 1000))
    signature = Signature.generate(timestamp, method, uri, SECRET_KEY)
    return {
        'Content-Type': 'application/json; charset=UTF-8',
        'X-Timestamp': timestamp,
        'X-API-KEY': API_KEY,
        'X-Customer': str(CUSTOMER_ID),
        'X-Signature': signature.decode('utf-8')
    }

def parse_count(cnt_str):
    """'< 10' strings to number conversion"""
    if isinstance(cnt_str, (int, float)):
        return int(cnt_str)
    if str(cnt_str).strip() == '< 10':
        return 10  # Conservative estimate
    return int(str(cnt_str).replace(',', ''))

def fetch_related_keywords(keyword, max_related=10):
    """
    네이버 광고 API에서 연관 키워드 목록을 조회합니다.

    Args:
        keyword (str): 기준 키워드
        max_related (int): 최대 연관 키워드 수

    Returns:
        list: 연관 키워드 목록 (각 항목은 dict: {'keyword', 'search_vol', 'competition', 'cpc'})
    """
    uri = '/keywordstool'
    method = 'GET'
    params = {
        'hintKeywords': keyword.replace(" ", ""),
        'showDetail': '1'
    }

    if not API_KEY:
        return []

    headers = get_header(method, uri)

    try:
        response = requests.get(BASE_URL + uri, params=params, headers=headers)
        if response.status_code == 200:
            data_list = response.json().get('keywordList', [])

            related_keywords = []
            for item in data_list:
                rel_keyword = item['relKeyword']

                # 기준 키워드 자신은 제외
                if rel_keyword.replace(" ", "").upper() == keyword.replace(" ", "").upper():
                    continue

                pc_cnt = parse_count(item['monthlyPcQcCnt'])
                mo_cnt = parse_count(item['monthlyMobileQcCnt'])
                total_vol = pc_cnt + mo_cnt

                # 검색량 1000 이상인 경우에만 포함
                if total_vol >= 1000:
                    related_keywords.append({
                        'keyword': rel_keyword,
                        'search_vol': total_vol,
                        'competition': item['compIdx'],
                        'cpc': item.get('bidAmt', 0)
                    })

                # 최대 개수 제한
                if len(related_keywords) >= max_related:
                    break

            return related_keywords
        else:
            print("API Call Failed ({}): {}".format(response.status_code, response.text))
            return []
    except Exception as e:
        print(" Request Error: {}".format(e))
        return []

def get_keywords_to_process(max_keywords=10, min_search_vol=5000):
    """
    DB에서 처리할 키워드를 조회합니다 (검색량 높은 순).

    Args:
        max_keywords (int): 최대 처리 키워드 수
        min_search_vol (int): 최소 검색량 기준

    Returns:
        list: (keyword, category, search_vol) 튜플 리스트
    """
    if not os.path.exists(DB_NAME):
        print(" Database {} not found.".format(DB_NAME))
        return []

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    try:
        query = """
        SELECT keyword, category, search_vol
        FROM trends
        WHERE search_vol >= ?
        ORDER BY search_vol DESC
        LIMIT ?
        """
        c.execute(query, (min_search_vol, max_keywords))
        results = c.fetchall()
        conn.close()
        return results
    except Exception as e:
        print(f" DB Query Error: {e}")
        conn.close()
        return []

def save_related_keywords(related_keywords, source_keyword, source_category):
    """
    연관 검색어를 DB에 저장합니다.

    Args:
        related_keywords (list): 연관 키워드 리스트
        source_keyword (str): 원본 키워드
        source_category (str): 원본 카테고리

    Returns:
        tuple: (저장된 개수, 중복된 개수)
    """
    if not related_keywords:
        return 0, 0

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    today = datetime.now().strftime("%Y-%m-%d")
    saved_count = 0
    duplicate_count = 0

    for item in related_keywords:
        keyword = item['keyword']
        search_vol = item['search_vol']
        competition = item['competition']
        cpc = item['cpc']

        # 중복 체크
        c.execute("""
        SELECT COUNT(*) FROM trends
        WHERE keyword = ?
        """, (keyword,))

        if c.fetchone()[0] > 0:
            duplicate_count += 1
            continue

        # 새 키워드 저장
        try:
            c.execute("""
            INSERT INTO trends (date, category, keyword, rank, ratio, rank_change, search_vol, cpc, competition)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                today,
                source_category,
                keyword,
                0,  # rank (연관 검색어는 순위 없음)
                0.0,  # ratio
                0,  # rank_change
                search_vol,
                cpc,
                competition
            ))
            saved_count += 1
        except Exception as e:
            print(f" DB Insert Error for '{keyword}': {e}")

    conn.commit()
    conn.close()

    return saved_count, duplicate_count

def run_recursion_search(depth=1, max_keywords=10, max_related_per_keyword=5, min_search_vol=5000):
    """
    재귀적으로 연관 검색어를 수집합니다.

    Args:
        depth (int): 재귀 깊이 (현재 미사용, 향후 확장용)
        max_keywords (int): 처리할 최대 키워드 수
        max_related_per_keyword (int): 키워드당 최대 연관 검색어 수
        min_search_vol (int): 최소 검색량 기준
    """
    print("=" * 60)
    print(" 연관 검색어 재귀 수집 시작")
    print("=" * 60)

    # 1. 처리할 키워드 조회
    keywords_to_process = get_keywords_to_process(max_keywords, min_search_vol)

    if not keywords_to_process:
        print(" 처리할 키워드가 없습니다.")
        return

    print(f" 처리할 키워드: {len(keywords_to_process)}개")
    print("-" * 60)

    total_saved = 0
    total_duplicates = 0

    # 2. 각 키워드에 대해 연관 검색어 수집
    for idx, (keyword, category, search_vol) in enumerate(keywords_to_process, 1):
        print(f"[{idx}/{len(keywords_to_process)}] '{keyword}' (검색량: {search_vol:,}) 처리 중...")

        # 연관 검색어 조회
        related_keywords = fetch_related_keywords(keyword, max_related_per_keyword)

        if related_keywords:
            print(f"   연관 검색어 발견: {len(related_keywords)}개")
            for rk in related_keywords:
                print(f"    - {rk['keyword']} (검색량: {rk['search_vol']:,}, 경쟁: {rk['competition']})")

            # DB에 저장 (조건: 검색량 >= 1000)
            saved, duplicates = save_related_keywords(related_keywords, keyword, category)
            total_saved += saved
            total_duplicates += duplicates

            print(f"   저장: {saved}개, 중복: {duplicates}개")
        else:
            print("   연관 검색어 없음")

        # API 호출 간 딜레이
        time.sleep(0.5)

    print("-" * 60)
    print(" 연관 검색어 수집 완료!")
    print(f"   총 저장: {total_saved}개")
    print(f"   총 중복: {total_duplicates}개")

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='연관 검색어 재귀 수집')
    parser.add_argument('--depth', type=int, default=1, help='재귀 깊이 (기본값: 1)')
    parser.add_argument('--max-keywords', type=int, default=10, help='처리할 최대 키워드 수 (기본값: 10)')
    parser.add_argument('--max-related', type=int, default=5, help='키워드당 최대 연관 검색어 수 (기본값: 5)')
    parser.add_argument('--min-vol', type=int, default=5000, help='최소 검색량 기준 (기본값: 5000)')

    args = parser.parse_args()

    run_recursion_search(
        depth=args.depth,
        max_keywords=args.max_keywords,
        max_related_per_keyword=args.max_related,
        min_search_vol=args.min_vol
    )
