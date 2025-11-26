import os
import time
import random
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv
import sys
from pathlib import Path

# 프로젝트 루트를 sys.path에 추가
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.db import database

# Load environment variables
load_dotenv()

NAVER_COOKIE = os.getenv("NAVER_COOKIE")
API_URL = "https://creator-advisor.naver.com/api/v6/trend/category"

# Headers for the request
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Referer": "https://creator-advisor.naver.com/trend",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    "Origin": "https://creator-advisor.naver.com",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
}

def fetch_trend_data(target_date, session):
    """
    Fetches trend data for a specific date using requests.
    """
    # IT·컴퓨터 카테고리만 수집
    params = {
        "categories": "IT·컴퓨터",
        "contentType": "text",
        "date": target_date,
        "hasRankChange": "true",
        "interval": "day",
        "limit": "20",
        "service": "naver_blog"
    }
    
    try:
        response = session.get(API_URL, params=params, headers=HEADERS, timeout=30)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Request failed with status: {response.status_code}")
            print(f"Response: {response.text[:300]}")
            return None
    except requests.RequestException as e:
        print(f"Request Error: {e}")
        return None

def parse_and_save(json_data, target_date):
    """
    Parses the API response and saves it to the database.
    중복 데이터는 자동으로 건너뜁니다.
    """
    if not json_data or 'data' not in json_data or not json_data['data']:
        print("No data found in response.")
        return False

    data_list = json_data['data']
    
    total_parsed = 0
    parsed_data = []

    for category_data in data_list:
        cat_name = category_data.get('category')
        query_list = category_data.get('queryList', [])

        if not query_list:
            continue

        for item in query_list:
            parsed_data.append({
                "date": target_date,
                "category": cat_name,
                "keyword": item['query'],
                "rank": item['rank'],
                "ratio": item['ratio'],
                "rank_change": item.get('rankChange', 0)
            })
            total_parsed += 1

    if parsed_data:
        new_count, duplicate_count = database.save_trend(parsed_data)
        print(f"파싱된 키워드: {total_parsed}개 | 새로 저장: {new_count}개 | 중복 건너뜀: {duplicate_count}개")
        return True
    
    print(f"No keywords found for {target_date}.")
    return False

def main(days_to_collect=3, delay_min=0.5, delay_max=1.0):
    """
    메인 함수
    
    Args:
        days_to_collect: 수집할 일수 (기본값: 3)
        delay_min: 최소 딜레이 시간(초) (기본값: 0.5)
        delay_max: 최대 딜레이 시간(초) (기본값: 1.0)
    """
    if not NAVER_COOKIE:
        print("Error: NAVER_COOKIE is not set in .env file.")
        return

    # Initialize Database
    database.init_db()

    # Create a session and set cookies
    session = requests.Session()
    session.headers.update({"Cookie": NAVER_COOKIE})

    # Set start date (Today)
    current_date = datetime.now()

    for i in range(days_to_collect):
        target_date = (current_date - timedelta(days=i)).strftime("%Y-%m-%d")
        print(f"[{i+1}/{days_to_collect}] Collecting data for: {target_date}")

        json_data = fetch_trend_data(target_date, session)
        
        if json_data:
            parse_and_save(json_data, target_date)
        else:
            print(f"Failed to fetch data for {target_date}. Cookie may have expired.")
        
        # Random delay to avoid rate limiting
        if i < days_to_collect - 1:
            delay = random.uniform(delay_min, delay_max)
            print(f"Waiting {delay:.1f}s...")
            time.sleep(delay)

    print("\n✅ Scraping completed!")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description='네이버 트렌드 데이터 수집')
    parser.add_argument('--days', type=int, default=3, help='수집할 일수 (기본값: 3)')
    parser.add_argument('--delay-min', type=float, default=0.5, help='최소 딜레이 시간(초) (기본값: 0.5)')
    parser.add_argument('--delay-max', type=float, default=1.0, help='최대 딜레이 시간(초) (기본값: 1.0)')
    args = parser.parse_args()
    
    main(days_to_collect=args.days, delay_min=args.delay_min, delay_max=args.delay_max)

if __name__ == "__main__":
    main()
