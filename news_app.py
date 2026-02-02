import re
import requests
import streamlit as st

# -----------------------------
# 유틸: 제목/요약에서 <b> 태그 제거
# -----------------------------
def clean_html(text: str) -> str:
    if not text:
        return ""
    # <b>...</b> 제거 (네이버 검색 API 응답 특성)
    text = text.replace("<b>", "").replace("</b>", "")
    # 혹시 들어올 수 있는 다른 태그도 간단 제거(선택)
    text = re.sub(r"<[^>]+>", "", text)
    return text


# -----------------------------
# 네이버 뉴스 검색 함수
# -----------------------------
def search_naver_news(keyword: str, client_id: str, client_secret: str, display: int = 5, sort: str = "sim"):
    url = "https://openapi.naver.com/v1/search/news.json"
    headers = {
        "X-Naver-Client-Id": client_id,
        "X-Naver-Client-Secret": client_secret,
    }
    params = {
        "query": keyword,
        "display": display,
        "sort": sort,   # sim(정확도), date(최신)
    }

    res = requests.get(url, headers=headers, params=params, timeout=10)
    return res


# -----------------------------
# Streamlit UI
# -----------------------------
st.set_page_config(page_title="네이버 뉴스 검색", page_icon="📰", layout="centered")
st.title("📰 네이버 뉴스 검색 (API 실습)")
st.caption("검색어를 입력하면 네이버 뉴스 API로 검색해서 제목을 보여줍니다.")

# ✅ secrets 우선 사용 (권장)
# .streamlit/secrets.toml 예시:
# NAVER_CLIENT_ID="yWZw0mQ0klVMW6gk4M2k"
# NAVER_CLIENT_SECRET="SFQ2HGCT7H"
client_id = st.secrets.get("NAVER_CLIENT_ID", "")
client_secret = st.secrets.get("NAVER_CLIENT_SECRET", "")

with st.sidebar:
    st.header("설정")
    display = st.slider("가져올 기사 수", min_value=1, max_value=20, value=5, step=1)
    sort = st.selectbox("정렬", options=["sim", "date"], format_func=lambda x: "정확도순(sim)" if x == "sim" else "최신순(date)")
    st.divider()
    st.markdown("### 🔑 API 키 설정")
    st.write("가능하면 `secrets.toml`에 저장하세요.")
    # secrets가 비어있으면 입력창 제공(수업용 편의)
    if not client_id or not client_secret:
        client_id = st.text_input("Client ID", value=client_id, type="password")
        client_secret = st.text_input("Client Secret", value=client_secret, type="password")

keyword = st.text_input("검색어를 입력하세요", placeholder="예: 인공지능, 날씨, 스포츠")
col1, col2 = st.columns([1, 1])
with col1:
    do_search = st.button("검색", use_container_width=True)
with col2:
    st.button("초기화", use_container_width=True, on_click=lambda: st.session_state.clear())

# 키 검증
if do_search:
    if not client_id or not client_secret:
        st.error("Client ID / Client Secret이 없습니다. 사이드바에서 입력하거나 secrets.toml에 설정해주세요.")
        st.stop()

    if not keyword.strip():
        st.warning("검색어를 입력해주세요.")
        st.stop()

    with st.spinner("네이버 뉴스 검색 중..."):
        res = search_naver_news(keyword.strip(), client_id, client_secret, display=display, sort=sort)

    st.write(f"상태 코드: `{res.status_code}`")

    if res.status_code == 200:
        data = res.json()
        items = data.get("items", []) or []

        if not items:
            st.info("검색 결과가 없습니다.")
        else:
            st.subheader(f"‘{keyword.strip()}’ 관련 뉴스 TOP {len(items)}")
            for i, item in enumerate(items, 1):
                title = clean_html(item.get("title", ""))
                link = item.get("link", "")
                desc = clean_html(item.get("description", ""))
                pub_date = item.get("pubDate", "")

                with st.container(border=True):
                    st.markdown(f"**{i}. {title}**")
                    if pub_date:
                        st.caption(f"🕒 {pub_date}")
                    if desc:
                        st.write(desc)
                    if link:
                        st.link_button("기사 링크 열기", link)

    elif res.status_code == 401:
        st.error("인증 오류(401): Client ID / Client Secret을 확인해주세요.")
    elif res.status_code == 429:
        st.error("호출 한도 초과(429): 잠시 후 다시 시도해주세요.")
    else:
        st.error(f"오류 발생: {res.status_code}")
        # 디버그용(수업에서는 주석 처리해도 됨)
        try:
            st.code(res.text)
        except Exception:
            pass

st.divider()
st.markdown(
    """
### 💡 수업용 한 줄 설명
- **GET 요청**으로 네이버에 “이 검색어 뉴스 주세요”라고 부탁하고  
- 네이버는 **JSON**으로 뉴스 목록을 주며  
- 우리는 그중 **title(제목)**만 꺼내서 화면에 보여줍니다.
"""
)
