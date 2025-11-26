#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블로그 키워드 추천 워크플로우 UI
Streamlit을 사용한 웹 인터페이스
"""
import streamlit as st
import subprocess
import sys
from pathlib import Path
import os
import sqlite3
import pandas as pd
from dotenv import load_dotenv, set_key

# 프로젝트 루트 경로 설정
PROJECT_ROOT = Path(__file__).resolve().parent
ENV_FILE = PROJECT_ROOT / ".env"
WORKFLOW_SCRIPT = PROJECT_ROOT / "scripts" / "run_workflow.py"

# 페이지 설정
st.set_page_config(
    page_title="블로그 키워드 추천 워크플로우",
    page_icon="🚀",
    layout="wide"
)

# 환경 변수 로드
load_dotenv(ENV_FILE)


def load_env_file():
    """환경 변수 파일을 읽어서 딕셔너리로 반환"""
    env_vars = {}
    if ENV_FILE.exists():
        try:
            with open(ENV_FILE, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip()
                        # 따옴표 제거
                        if (value.startswith('"') and value.endswith('"')) or \
                           (value.startswith("'") and value.endswith("'")):
                            value = value[1:-1]
                        env_vars[key] = value
        except Exception as e:
            st.error(f"환경 변수 파일 읽기 오류: {e}")
    return env_vars


def save_env_file(env_vars):
    """환경 변수 딕셔너리를 파일에 저장"""
    # 기존 파일 읽기
    existing_lines = []
    existing_keys = set()
    
    if ENV_FILE.exists():
        with open(ENV_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                stripped = line.strip()
                if stripped and not stripped.startswith('#') and '=' in stripped:
                    key = stripped.split('=', 1)[0].strip()
                    existing_keys.add(key)
                    if key in env_vars:
                        # 값에 따옴표가 있으면 제거하고 다시 추가
                        value = env_vars[key]
                        # 값에 공백이나 특수문자가 있으면 따옴표로 감싸기
                        if ' ' in value or '"' in value or "'" in value:
                            escaped_value = value.replace('"', '\\"')
                            value = f'"{escaped_value}"'
                        existing_lines.append(f"{key}={value}\n")
                    else:
                        existing_lines.append(line)
                else:
                    # 주석이나 빈 줄은 그대로 유지
                    existing_lines.append(line)
    
    # 새로 추가된 키들
    written_keys = set()
    for line in existing_lines:
        if '=' in line:
            written_keys.add(line.split('=', 1)[0].strip())
    
    for key, value in env_vars.items():
        if key not in written_keys:
            # 값에 공백이나 특수문자가 있으면 따옴표로 감싸기
            if ' ' in value or '"' in value or "'" in value:
                escaped_value = value.replace('"', '\\"')
                value = f'"{escaped_value}"'
            existing_lines.append(f"{key}={value}\n")
    
    with open(ENV_FILE, 'w', encoding='utf-8') as f:
        f.writelines(existing_lines)


def run_workflow():
    """워크플로우 스크립트 실행"""
    try:
        result = subprocess.run(
            [sys.executable, str(WORKFLOW_SCRIPT)],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)


def run_scraper(days=10, delay_min=0.5, delay_max=1.0):
    """스크래퍼 직접 실행 (빠른 수집)"""
    try:
        scraper_path = PROJECT_ROOT / "src" / "scraper.py"
        result = subprocess.run(
            [sys.executable, str(scraper_path), 
             "--days", str(days),
             "--delay-min", str(delay_min),
             "--delay-max", str(delay_max)],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)


def query_db_data(days=10):
    """지정된 일수만큼의 DB 데이터 조회"""
    db_path = get_db_path()
    if not db_path.exists():
        return None, "DB 파일이 존재하지 않습니다."
    
    try:
        conn = sqlite3.connect(str(db_path))
        c = conn.cursor()
        
        # 최근 N일 데이터 조회
        from datetime import datetime, timedelta
        cutoff_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        
        query = """
        SELECT 
            date,
            keyword,
            rank,
            search_vol,
            competition,
            published_at
        FROM trends
        WHERE date >= ?
        ORDER BY date DESC, rank ASC
        LIMIT 500
        """
        
        c.execute(query, (cutoff_date,))
        results = c.fetchall()
        conn.close()
        
        return results, None
    except Exception as e:
        return None, f"오류 발생: {str(e)}"


def get_db_path():
    """DB 파일 경로 반환"""
    return PROJECT_ROOT / "data" / "trends.db"


def get_db_stats():
    """DB 통계 정보 반환"""
    db_path = get_db_path()
    if not db_path.exists():
        return None, None, None, None

    try:
        conn = sqlite3.connect(str(db_path))
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM trends")
        total = c.fetchone()[0]
        c.execute("SELECT COUNT(DISTINCT date) FROM trends")
        date_count = c.fetchone()[0]
        c.execute("SELECT MAX(date) FROM trends")
        latest_date = c.fetchone()[0]

        # 중복 데이터 체크 (같은 날짜, 카테고리, 키워드가 여러 개인 경우)
        c.execute("""
            SELECT COUNT(*) FROM (
                SELECT date, category, keyword, COUNT(*) as cnt
                FROM trends
                GROUP BY date, category, keyword
                HAVING cnt > 1
            )
        """)
        duplicate_groups = c.fetchone()[0]

        conn.close()
        return total, date_count, latest_date, duplicate_groups
    except Exception as e:
        return None, None, str(e), None


def run_related_search(max_keywords=5, max_related=5, min_vol=5000):
    """연관 키워드 검색 실행"""
    try:
        import subprocess
        import sys
        from pathlib import Path

        # 프로젝트 루트 경로
        PROJECT_ROOT = Path(__file__).resolve().parent

        result = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "src" / "recursion_search.py"),
             "--max-keywords", str(max_keywords),
             "--max-related", str(max_related),
             "--min-vol", str(min_vol)],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)


def get_keywords_for_selection(min_search_vol=1000, limit=100):
    """DB에서 선택 가능한 키워드 목록 조회"""
    db_path = get_db_path()
    if not db_path.exists():
        return None, "DB 파일이 존재하지 않습니다."
    
    try:
        conn = sqlite3.connect(str(db_path))
        query = """
        SELECT DISTINCT keyword, category, search_vol, competition
        FROM trends
        WHERE search_vol >= ?
        ORDER BY search_vol DESC
        LIMIT ?
        """
        df = pd.read_sql_query(query, conn, params=(min_search_vol, limit))
        conn.close()
        return df, None
    except Exception as e:
        return None, f"오류 발생: {str(e)}"


def run_related_search_for_keywords(selected_keywords, max_related=5):
    """선택된 키워드들에 대해 연관 검색어 검색 실행"""
    # recursion_search 모듈 import
    sys.path.insert(0, str(PROJECT_ROOT))
    from src.recursion_search import fetch_related_keywords, save_related_keywords

    results = []
    total_saved = 0
    total_duplicates = 0

    for idx, row in enumerate(selected_keywords, 1):
        keyword = row['keyword']
        category = row['category']
        search_vol = row['search_vol']

        result_text = f"[{idx}/{len(selected_keywords)}] '{keyword}' (검색량: {search_vol:,}) 처리 중...\n"

        # 연관 검색어 조회
        related_keywords = fetch_related_keywords(keyword, max_related)

        if related_keywords:
            result_text += f"   연관 검색어 발견: {len(related_keywords)}개\n"
            for rk in related_keywords:
                result_text += f"    - {rk['keyword']} (검색량: {rk['search_vol']:,}, 경쟁: {rk['competition']})\n"

            # DB에 저장
            saved, duplicates = save_related_keywords(related_keywords, keyword, category)
            total_saved += saved
            total_duplicates += duplicates

            result_text += f"   저장: {saved}개, 중복: {duplicates}개\n"
        else:
            result_text += "   연관 검색어 없음\n"

        results.append(result_text)

        # API 호출 간 딜레이
        import time
        time.sleep(0.5)

    summary = f"\n{'='*60}\n"
    summary += f"연관 검색어 수집 완료!\n"
    summary += f"   총 저장: {total_saved}개\n"
    summary += f"   총 중복: {total_duplicates}개\n"

    return True, "\n".join(results) + summary, ""


def get_recommended_keywords(limit=10):
    """블로그 작성에 적합한 키워드 추천 목록 조회"""
    db_path = get_db_path()
    if not db_path.exists():
        return None, "DB 파일이 존재하지 않습니다."

    try:
        conn = sqlite3.connect(str(db_path))
        c = conn.cursor()

        # auto_blogger.py의 로직과 유사하게 최적 키워드 조회
        # GROUP BY로 중복 키워드 제거
        query = """
        SELECT keyword, MAX(search_vol) as search_vol, competition, published_at, category
        FROM trends
        WHERE search_vol >= 1000
          AND (competition IS NULL OR competition != '높음')
          AND (published_at IS NULL OR published_at < datetime('now', '-7 days'))
        GROUP BY keyword
        ORDER BY search_vol DESC
        LIMIT ?
        """

        c.execute(query, (limit,))
        results = c.fetchall()
        conn.close()

        return results, None
    except Exception as e:
        return None, f"오류 발생: {str(e)}"


def generate_blog_content_for_keyword(keyword_info):
    """선택된 키워드로 블로그 콘텐츠 생성"""
    keyword = keyword_info['keyword']
    search_vol = keyword_info['search_vol']
    competition = keyword_info['competition']

    # auto_blogger.py의 프롬프트와 유사하게 구성
    prompt = f"""
    You are a professional Korean blog content writer. Using web search results (if accessible) or your extensive knowledge base, write a high-quality, informative, and engaging blog post in Korean based on the provided keyword: "{keyword}".

    **Key Details:**
    - **Keyword:** {keyword}
    - **Search Volume:** {search_vol}
    - **Competition:** {competition}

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
        result = subprocess.run(
            ["gemini", "-p", prompt],
            capture_output=True,
            text=True,
            encoding='utf-8',
            check=True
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


def mark_keyword_as_published(keyword):
    """키워드를 발행됨으로 표시"""
    db_path = get_db_path()
    if not db_path.exists():
        return False, "DB 파일이 존재하지 않습니다."

    try:
        conn = sqlite3.connect(str(db_path))
        c = conn.cursor()
        c.execute("UPDATE trends SET published_at = CURRENT_TIMESTAMP WHERE keyword = ?", (keyword,))
        conn.commit()
        conn.close()
        return True, f"'{keyword}' 키워드가 발행됨으로 표시되었습니다."
    except Exception as e:
        return False, f"오류 발생: {str(e)}"


def reset_db_data():
    """DB의 모든 데이터 삭제 (테이블 구조는 유지)"""
    db_path = get_db_path()
    if not db_path.exists():
        return False, "DB 파일이 존재하지 않습니다."
    
    try:
        conn = sqlite3.connect(str(db_path))
        c = conn.cursor()
        c.execute("DELETE FROM trends")
        deleted_count = c.rowcount
        conn.commit()
        conn.close()
        return True, f"{deleted_count}개의 레코드가 삭제되었습니다."
    except Exception as e:
        return False, f"오류 발생: {str(e)}"


def reset_db_complete():
    """DB 완전 초기화 (테이블 삭제 후 재생성)"""
    db_path = get_db_path()
    
    try:
        # DB 모듈 import
        sys.path.insert(0, str(PROJECT_ROOT))
        from src.db import database
        
        # 테이블 삭제
        if db_path.exists():
            conn = sqlite3.connect(str(db_path))
            c = conn.cursor()
            c.execute("DROP TABLE IF EXISTS trends")
            conn.commit()
            conn.close()
        
        # 테이블 재생성
        database.init_db()
        return True, "DB가 완전히 초기화되었습니다."
    except Exception as e:
        return False, f"오류 발생: {str(e)}"


# 메인 UI
st.title("🚀 블로그 키워드 추천 워크플로우")
st.markdown("---")

# 사이드바 - 환경 변수 설정
with st.sidebar:
    st.header("⚙️ 환경 변수 설정")
    
    # 현재 환경 변수 로드
    env_vars = load_env_file()
    
    # NAVER_COOKIE 편집
    st.subheader("네이버 쿠키 설정")
    current_cookie = env_vars.get("NAVER_COOKIE", "")
    new_cookie = st.text_area(
        "NAVER_COOKIE",
        value=current_cookie,
        height=100,
        help="네이버 Creator Advisor에서 가져온 쿠키 값을 입력하세요"
    )
    
    # 다른 환경 변수들도 표시 (읽기 전용)
    st.subheader("기타 환경 변수")
    other_vars = {k: v for k, v in env_vars.items() if k != "NAVER_COOKIE"}
    
    for key, value in other_vars.items():
        st.text_input(
            key,
            value=value,
            disabled=True,
            key=f"env_{key}"
        )
    
    # 저장 버튼
    if st.button("💾 환경 변수 저장", type="primary", use_container_width=True):
        if new_cookie != current_cookie:
            env_vars["NAVER_COOKIE"] = new_cookie
            save_env_file(env_vars)
            st.success("✅ 환경 변수가 저장되었습니다!")
            st.rerun()
        else:
            st.info("변경사항이 없습니다.")
    
    st.markdown("---")
    
    # DB 초기화 섹션
    st.header("🗄️ 데이터베이스 관리")
    
    # DB 상태 표시
    stats = get_db_stats()
    total, date_count, latest_date, duplicate_groups = stats
    if total is not None:
        status_text = f"📊 현재 상태:\n- 총 레코드: {total:,}개\n- 수집 날짜: {date_count}일\n- 최신 데이터: {latest_date or '없음'}"
        if duplicate_groups and duplicate_groups > 0:
            status_text += f"\n- ⚠️ 중복 그룹: {duplicate_groups}개 (정리 필요)"
        else:
            status_text += f"\n- ✅ 중복 없음"
        st.info(status_text)
    else:
        st.warning("DB 파일이 없거나 오류가 발생했습니다.")
    
    # 초기화 옵션
    reset_option = st.radio(
        "초기화 옵션 선택",
        ["데이터만 삭제", "완전 초기화 (테이블 재생성)"],
        help="데이터만 삭제: 모든 레코드를 삭제하지만 테이블 구조는 유지\n완전 초기화: 테이블을 삭제하고 다시 생성"
    )
    
    # 확인 체크박스
    confirm_reset = st.checkbox("⚠️ 초기화를 확인합니다", key="confirm_reset")
    
    # 초기화 버튼
    if st.button("🗑️ DB 초기화", type="secondary", use_container_width=True, disabled=not confirm_reset):
        if confirm_reset:
            with st.spinner("DB 초기화 중..."):
                if reset_option == "데이터만 삭제":
                    success, message = reset_db_data()
                else:
                    success, message = reset_db_complete()
                
                if success:
                    st.success(f"✅ {message}")
                    st.rerun()
                else:
                    st.error(f"❌ {message}")
        else:
            st.warning("확인 체크박스를 선택해주세요.")

# 메인 영역
col1, col2 = st.columns([2, 1])

with col1:
    # 탭 생성
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📋 워크플로우 실행", "⚡ 빠른 데이터 수집", "📊 DB 데이터 조회", "🔍 연관 키워드 검색", "✍️ 키워드 추천"])
    
    with tab1:
        st.markdown("""
        이 워크플로우는 다음 단계를 수행합니다:
        1. 📡 트렌드 데이터 수집 (3일치)
        2. 📊 DB 상태 확인
        3. 🎯 최적 키워드 추천
        4. ✅ 추천 키워드 사용 처리
        """)
        
        if st.button("▶️ 워크플로우 실행", type="primary", use_container_width=True):
            with st.spinner("워크플로우 실행 중..."):
                success, stdout, stderr = run_workflow()
                
                if success:
                    st.success("✅ 워크플로우가 성공적으로 완료되었습니다!")
                else:
                    st.error("❌ 워크플로우 실행 중 오류가 발생했습니다.")
                
                # 실행 결과 표시
                with st.expander("📄 실행 결과 보기", expanded=True):
                    if stdout:
                        st.text(stdout)
                    if stderr:
                        st.error(stderr)
    
    with tab2:
        st.markdown("""
        **빠른 데이터 수집**: 워크플로우 없이 데이터만 빠르게 수집합니다.
        - 딜레이를 줄여서 더 빠르게 수집 가능
        - 원하는 일수만큼 수집 가능
        """)
        
        col2_1, col2_2 = st.columns(2)
        with col2_1:
            days_input = st.number_input("수집할 일수", min_value=1, max_value=30, value=10, step=1)
        with col2_2:
            delay_input = st.slider("요청 간 딜레이 (초)", min_value=0.1, max_value=3.0, value=0.5, step=0.1)
        
        st.info(f"💡 {days_input}일치 데이터를 수집하며, 각 요청 사이에 {delay_input}초 대기합니다.")
        st.info(f"⏱️ 예상 소요 시간: 약 {days_input * delay_input:.1f}초")
        
        if st.button("⚡ 빠른 데이터 수집 시작", type="primary", use_container_width=True):
            with st.spinner(f"{days_input}일치 데이터 수집 중..."):
                success, stdout, stderr = run_scraper(days=days_input, delay_min=delay_input, delay_max=delay_input+0.1)
                
                if success:
                    st.success(f"✅ {days_input}일치 데이터 수집이 완료되었습니다!")
                else:
                    st.error("❌ 데이터 수집 중 오류가 발생했습니다.")
                
                # 실행 결과 표시
                with st.expander("📄 실행 결과 보기", expanded=True):
                    if stdout:
                        st.text(stdout)
                    if stderr:
                        st.error(stderr)
    
    with tab3:
        st.markdown("""
        **DB 데이터 조회**: 저장된 데이터를 조회합니다.
        """)
        
        query_days = st.number_input("조회할 일수", min_value=1, max_value=30, value=10, step=1, key="query_days")
        
        if st.button("📊 데이터 조회", type="primary", use_container_width=True):
            with st.spinner(f"최근 {query_days}일치 데이터 조회 중..."):
                results, error = query_db_data(days=query_days)
                
                if error:
                    st.error(f"❌ {error}")
                elif results:
                    st.success(f"✅ {len(results)}개의 레코드를 찾았습니다.")
                    
                    # 데이터프레임으로 표시
                    df = pd.DataFrame(results, columns=["날짜", "키워드", "순위", "검색량", "경쟁강도", "작성일"])
                    
                    # 날짜별 그룹화
                    st.subheader("📈 날짜별 통계")
                    date_stats = df.groupby("날짜").agg({
                        "키워드": "count",
                        "검색량": "sum"
                    }).rename(columns={"키워드": "키워드 수", "검색량": "총 검색량"})
                    st.dataframe(date_stats, use_container_width=True)
                    
                    # 상세 데이터
                    st.subheader("📋 상세 데이터")
                    st.dataframe(df, use_container_width=True, height=400)
                    
                    # CSV 다운로드
                    csv = df.to_csv(index=False).encode('utf-8-sig')
                    st.download_button(
                        label="📥 CSV로 다운로드",
                        data=csv,
                        file_name=f"trends_data_{query_days}days.csv",
                        mime="text/csv"
                    )
                else:
                    st.warning("조회된 데이터가 없습니다.")

    with tab4:
        st.markdown("""
        **연관 키워드 검색**: DB에 저장된 키워드들의 연관 검색어를 찾아서 DB에 추가합니다.
        - 검색량 1000 이상인 연관 검색어만 저장
        - 중복 키워드는 자동으로 건너뜀
        """)

        # 설정 옵션
        col4_1, col4_2 = st.columns(2)
        with col4_1:
            min_vol_filter = st.number_input("최소 검색량 필터", min_value=100, max_value=100000, value=1000, step=500, key="min_vol_filter")
        with col4_2:
            max_related_input = st.number_input("키워드당 연관 검색어 수", min_value=1, max_value=30, value=5, step=1, key="max_related")

        # 키워드 목록 조회
        keywords_df, error = get_keywords_for_selection(min_search_vol=min_vol_filter, limit=100)
        
        if error:
            st.error(f"❌ {error}")
        elif keywords_df is not None and len(keywords_df) > 0:
            st.markdown(f"### 📋 키워드 목록 ({len(keywords_df)}개)")
            st.caption("처리할 키워드를 선택하세요.")
            
            # 데이터프레임에 선택 컬럼 추가
            keywords_df.insert(0, '선택', False)
            
            # 컬럼명 한글화
            keywords_df.columns = ['선택', '키워드', '카테고리', '검색량', '경쟁강도']
            
            # 편집 가능한 데이터프레임으로 표시
            edited_df = st.data_editor(
                keywords_df,
                column_config={
                    "선택": st.column_config.CheckboxColumn(
                        "선택",
                        help="연관 검색어를 찾을 키워드 선택",
                        default=False,
                    ),
                    "검색량": st.column_config.NumberColumn(
                        "검색량",
                        format="%d",
                    ),
                },
                disabled=["키워드", "카테고리", "검색량", "경쟁강도"],
                hide_index=True,
                use_container_width=True,
                height=400,
                key="keyword_selector"
            )
            
            # 선택된 키워드 확인
            selected_df = edited_df[edited_df['선택'] == True]
            selected_count = len(selected_df)
            
            if selected_count > 0:
                st.info(f"💡 선택된 키워드 {selected_count}개에 대해 각각 최대 {max_related_input}개의 연관 검색어를 찾습니다.")
                
                # 선택된 키워드 미리보기
                with st.expander(f"📌 선택된 키워드 ({selected_count}개)", expanded=False):
                    for _, row in selected_df.iterrows():
                        st.write(f"• **{row['키워드']}** (검색량: {row['검색량']:,}, 카테고리: {row['카테고리']})")
            else:
                st.warning("⚠️ 키워드를 선택해주세요.")
            
            # 검색 실행 버튼
            if st.button("🔍 연관 키워드 검색 시작", type="primary", use_container_width=True, disabled=(selected_count == 0)):
                # 선택된 키워드 데이터 준비
                selected_keywords = []
                for _, row in selected_df.iterrows():
                    selected_keywords.append({
                        'keyword': row['키워드'],
                        'category': row['카테고리'],
                        'search_vol': row['검색량']
                    })
                
                with st.spinner(f"연관 키워드 검색 중... (키워드 {selected_count}개)"):
                    success, stdout, stderr = run_related_search_for_keywords(
                        selected_keywords=selected_keywords,
                        max_related=max_related_input
                    )

                    if success:
                        st.success("✅ 연관 키워드 검색이 완료되었습니다!")
                    else:
                        st.error("❌ 연관 키워드 검색 중 오류가 발생했습니다.")

                    # 실행 결과 표시
                    with st.expander("📄 실행 결과 보기", expanded=True):
                        if stdout:
                            st.text(stdout)
                        if stderr:
                            st.error(stderr)
        else:
            st.warning("조회된 키워드가 없습니다. 먼저 데이터를 수집해주세요.")

    with tab5:
        st.markdown("""
        **키워드 추천**: DB에서 블로그 작성에 적합한 키워드들을 추천합니다.
        - 검색량 1000 이상
        - 경쟁강도 '높음' 제외
        - 최근 7일 이내 발행되지 않은 키워드
        """)

        # 추천 키워드 조회
        recommended_keywords, error = get_recommended_keywords(limit=20)

        if error:
            st.error(f"❌ {error}")
        elif recommended_keywords and len(recommended_keywords) > 0:
            st.markdown(f"### 📋 추천 키워드 목록 ({len(recommended_keywords)}개)")

            # 키워드 선택을 위한 데이터 준비
            df = pd.DataFrame(recommended_keywords, columns=["키워드", "검색량", "경쟁강도", "발행일", "카테고리"])

            # 날짜 포맷팅
            df["발행일"] = df["발행일"].apply(lambda x: x[:10] if x else "미발행")

            # 선택 컬럼 추가
            df.insert(0, '선택', False)

            # 컬럼명 유지
            display_df = df.copy()

            # 편집 가능한 데이터프레임으로 표시
            edited_df = st.data_editor(
                display_df,
                column_config={
                    "선택": st.column_config.CheckboxColumn(
                        "선택",
                        help="블로그 작성을 위해 선택",
                        default=False,
                    ),
                    "검색량": st.column_config.NumberColumn(
                        "검색량",
                        format="%d",
                    ),
                },
                disabled=["키워드", "검색량", "경쟁강도", "발행일", "카테고리"],
                hide_index=True,
                use_container_width=True,
                height=400,
                key="keyword_recommendation_selector"
            )

            # 선택된 키워드 확인
            selected_df = edited_df[edited_df['선택'] == True]
            selected_count = len(selected_df)

            if selected_count > 0:
                st.info(f"💡 선택된 키워드 {selected_count}개로 블로그 콘텐츠를 생성합니다.")

                # 선택된 키워드 미리보기
                with st.expander(f"📌 선택된 키워드 ({selected_count}개)", expanded=False):
                    for _, row in selected_df.iterrows():
                        status = "✅ 작성 가능" if row['발행일'] == "미발행" else f"⏰ {row['발행일']} 발행"
                        st.write(f"• **{row['키워드']}** (검색량: {row['검색량']:,}, 경쟁: {row['경쟁강도']}) - {status}")

                # 블로그 생성 옵션
                col5_1, col5_2 = st.columns([1, 1])
                with col5_1:
                    generate_option = st.radio(
                        "생성 옵션",
                        ["첫 번째 키워드만", "모든 선택 키워드"],
                        help="첫 번째 키워드만: 선택된 키워드 중 첫 번째 것만 생성\n모든 선택 키워드: 선택된 모든 키워드에 대해 생성"
                    )

                with col5_2:
                    mark_published = st.checkbox(
                        "발행됨으로 표시",
                        value=True,
                        help="콘텐츠 생성 후 해당 키워드를 발행됨으로 표시합니다."
                    )

                # 생성 버튼
                if st.button("✍️ 블로그 콘텐츠 생성", type="primary", use_container_width=True):
                    # 처리할 키워드 결정
                    if generate_option == "첫 번째 키워드만":
                        target_keywords = selected_df.head(1)
                    else:
                        target_keywords = selected_df

                    results = []
                    success_count = 0

                    with st.spinner(f"블로그 콘텐츠 생성 중... ({len(target_keywords)}개)"):
                        for idx, (_, row) in enumerate(target_keywords.iterrows(), 1):
                            keyword_info = {
                                'keyword': row['키워드'],
                                'search_vol': row['검색량'],
                                'competition': row['경쟁강도']
                            }

                            st.write(f"**[{idx}/{len(target_keywords)}] '{row['키워드']}' 처리 중...**")

                            # 블로그 콘텐츠 생성
                            content = generate_blog_content_for_keyword(keyword_info)

                            if content:
                                # 파일로 저장
                                output_file = PROJECT_ROOT / "data" / f"blog_draft_{row['키워드'].replace(' ', '_')}.md"
                                try:
                                    with open(output_file, "w", encoding="utf-8") as f:
                                        f.write(content)
                                    results.append(f"✅ '{row['키워드']}' 콘텐츠 생성 완료: {output_file}")
                                    success_count += 1

                                    # 발행됨으로 표시
                                    if mark_published:
                                        mark_success, mark_message = mark_keyword_as_published(row['키워드'])
                                        if mark_success:
                                            results.append(f"   └─ {mark_message}")
                                        else:
                                            results.append(f"   └─ 발행 표시 실패: {mark_message}")

                                except Exception as e:
                                    results.append(f"❌ '{row['키워드']}' 파일 저장 실패: {str(e)}")
                            else:
                                results.append(f"❌ '{row['키워드']}' 콘텐츠 생성 실패")

                            # 진행률 표시
                            progress_bar = st.progress(idx / len(target_keywords))

                        progress_bar.empty()

                    # 결과 표시
                    st.success(f"블로그 콘텐츠 생성 완료! (성공: {success_count}/{len(target_keywords)}개)")

                    with st.expander("📄 생성 결과 보기", expanded=True):
                        for result in results:
                            st.write(result)

                    # 생성된 파일 목록
                    if success_count > 0:
                        st.info("📁 생성된 파일들은 `data/` 폴더에서 확인할 수 있습니다.")
        else:
            st.warning("추천할 키워드가 없습니다. 먼저 데이터를 수집해주세요.")

with col2:
    st.header("ℹ️ 정보")
    st.markdown("""
    ### 사용 방법
    1. 사이드바에서 네이버 쿠키를 설정하세요
    2. "환경 변수 저장" 버튼을 클릭하세요
    3. "워크플로우 실행" 버튼을 클릭하세요
    
    ### 쿠키 가져오기
    1. 네이버 Creator Advisor 페이지 접속
    2. F12 → Network 탭 열기
    3. 페이지 새로고침
    4. 요청 선택 → Headers → Cookie 값 복사
    5. 사이드바에 붙여넣기
    """)
    
    # DB 상태 확인 (간단히)
    stats = get_db_stats()
    total, date_count, latest_date, duplicate_groups = stats
    if total is not None:
        st.metric("총 키워드 수", f"{total:,}개")
        st.metric("수집 날짜 수", f"{date_count}일")
        st.metric("최신 데이터", latest_date or "없음")
        if duplicate_groups and duplicate_groups > 0:
            st.warning(f"⚠️ 중복 그룹: {duplicate_groups}개")
        else:
            st.success("✅ 중복 없음")
    elif latest_date and isinstance(latest_date, str) and "오류" in latest_date:
        st.warning(f"DB 조회 오류: {latest_date}")
    else:
        st.info("DB 파일이 아직 생성되지 않았습니다.")

# 하단에 최근 실행 결과 저장 (세션 상태 사용)
if 'last_output' not in st.session_state:
    st.session_state.last_output = ""

if 'last_error' not in st.session_state:
    st.session_state.last_error = ""

