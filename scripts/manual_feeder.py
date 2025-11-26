import json
import os
import datetime
from pathlib import Path
import sys

# 프로젝트 루트를 sys.path에 추가
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.db import database

SCRIPT_DIR = PROJECT_ROOT
INPUT_FILE = str(SCRIPT_DIR / "data" / "keywords.json")

def feed_keywords_from_json():
    """
    Reads keywords from a JSON file (keywords.json) and saves them to the database.
    Expected JSON structure:
    {
        "category": "Category Name",
        "queryList": [
            { "query": "keyword", "rank": 1, "ratio": 0.001, "rankChange": 0 },
            ...
        ]
    }
    """
    if not os.path.exists(INPUT_FILE):
        print(f"Error: Input file '{INPUT_FILE}' not found.")
        print("Please create 'keywords.json' with the trend data.")
        return

    try:
        with open(INPUT_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON: {e}")
        return

    # Handle potential wrapping (e.g. if user pasted multiple JSON objects or a list)
    # For now, assume the structure provided by user (single object or dict)
    
    category = data.get("category", "Manual_Input")
    query_list = data.get("queryList", [])

    if not query_list:
        print("Error: 'queryList' not found or empty in JSON.")
        return

    current_date = datetime.date.today().strftime("%Y-%m-%d")
    
    data_to_save = []
    for item in query_list:
        data_to_save.append({
            "date": current_date,
            "category": category,
            "keyword": item.get('query'),
            "rank": item.get('rank'),
            "ratio": item.get('ratio', 0.0),
            "rank_change": item.get('rankChange', 0) if item.get('rankChange') is not None else 0
        })
    
    print(f"Preparing to save {len(data_to_save)} keywords from category '{category}'...")
    database.save_trend(data_to_save)

if __name__ == "__main__":
    feed_keywords_from_json()
