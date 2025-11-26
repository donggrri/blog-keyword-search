import os
import time
import hmac
import hashlib
import base64
import requests
import sqlite3
from dotenv import load_dotenv

# 1. Load Environment Variables
load_dotenv()
API_KEY = os.getenv("NAVER_API_KEY")
SECRET_KEY = os.getenv("NAVER_SECRET_KEY")
CUSTOMER_ID = os.getenv("NAVER_CUSTOMER_ID")

# Check if keys are present (skipping strict exit to allow user to set them later)
if not all([API_KEY, SECRET_KEY, CUSTOMER_ID]):
    print("⚠️ Warning: One or more Naver API keys are missing in .env file.")
    print("Please set NAVER_API_KEY, NAVER_SECRET_KEY, and NAVER_CUSTOMER_ID.")

from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_NAME = str(PROJECT_ROOT / "data" / "trends.db")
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
        return 10 # Conservative estimate
    return int(str(cnt_str).replace(',', ''))

def fetch_search_volume(keyword):
    """Fetches search volume and competition for a keyword via API"""
    uri = '/keywordstool'
    method = 'GET'
    # Remove spaces for the API request as they might cause 400 errors
    params = {
        'hintKeywords': keyword.replace(" ", ""),
        'showDetail': '1'
    }
    
    if not API_KEY:
        return None

    headers = get_header(method, uri)
    
    try:
        response = requests.get(BASE_URL + uri, params=params, headers=headers)
        if response.status_code == 200:
            data_list = response.json().get('keywordList', [])
            
            # Exact match check
            target_keyword = keyword.replace(" ", "").upper()
            
            for item in data_list:
                item_keyword = item['relKeyword'].replace(" ", "").upper()
                
                if item_keyword == target_keyword:
                    pc_cnt = parse_count(item['monthlyPcQcCnt'])
                    mo_cnt = parse_count(item['monthlyMobileQcCnt'])
                    total_vol = pc_cnt + mo_cnt
                    comp_idx = item['compIdx'] # High, Mid, Low
                    bid_price = item.get('bidAmt', 0) 
                    
                    return {
                        'search_vol': total_vol,
                        'competition': comp_idx,
                        'cpc': bid_price
                    }
            return None 
        else:
            print(f"⚠️ API Call Failed ({response.status_code}): {response.text}")
            return None
    except Exception as e:
        print(f"❌ Request Error: {e}")
        return None

def run_enricher():
    if not os.path.exists(DB_NAME):
        print(f"❌ Database {DB_NAME} not found.")
        return

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # 1. Select keywords that need update (search_vol = 0)
    print("🔍 querying update target keywords...")
    
    # Note: We use rowid to identify unique rows. 
    # If the schema was created without rowid, this would fail, but default SQLite tables have it.
    try:
        c.execute("SELECT rowid, keyword FROM trends WHERE search_vol = 0")
    except sqlite3.OperationalError as e:
        print(f"❌ Database Error: {e}")
        print("Ensure the 'trends' table exists and has 'search_vol' column.")
        return

    targets = c.fetchall()
    
    total_targets = len(targets)
    print(f"🚀 Enriching {total_targets} keywords.")
    
    updated_count = 0
    
    for idx, (row_id, keyword) in enumerate(targets, 1):
        print(f"[{idx}/{total_targets}] '{keyword}' fetching...", end=" ")
        
        result = fetch_search_volume(keyword)
        
        if result:
            try:
                c.execute('''
                    UPDATE trends 
                    SET search_vol = ?, competition = ?, cpc = ?
                    WHERE rowid = ?
                ''', (result['search_vol'], result['competition'], result.get('cpc', 0), row_id))
                conn.commit()
                print(f"✅ Done (Vol: {result['search_vol']}, Comp: {result['competition']})")
                updated_count += 1
            except Exception as e:
                print(f"❌ DB Update Failed: {e}")
        else:
            print("pass (No Data or API Error)")
            
        # Rate limiting
        time.sleep(0.2) 
        
    conn.close()
    print(f"\n🎉 Finished! Updated {updated_count} records.")

if __name__ == "__main__":
    run_enricher()
