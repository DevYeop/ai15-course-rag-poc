"""Streamlit client for local or deployed course Q&A."""

import os
from pathlib import Path

from dotenv import load_dotenv
import httpx
import streamlit as st

load_dotenv(Path(__file__).resolve().with_name(".env"))
API_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
CHOICES = {"demo": "키 없는 데모", "openai": "OpenAI", "claude": "Claude"}

st.set_page_config(page_title="강의자료 Q&A")
st.title("강의자료 Q&A")
st.link_button("실습용 PDF 열기", f"{API_URL}/sample")

try:
    status = httpx.get(f"{API_URL}/health", timeout=5)
    status.raise_for_status()
    health = status.json()
except (httpx.HTTPError, ValueError):
    st.error("질문 서버에 연결할 수 없습니다. FastAPI 실행 상태와 API 주소를 확인하세요.")
    st.stop()

if not health["ready"]:
    st.error("질문 서버에 모델과 데이터베이스 연결 설정이 필요합니다.")
    st.stop()

with st.form("ask"):
    provider = st.selectbox("답변 방식", health["providers"], format_func=CHOICES.get)
    question = st.text_input("질문", placeholder="임베딩 벡터는 몇 차원인가요?", max_chars=800)
    submitted = st.form_submit_button("질문하기", type="primary")

if submitted:
    st.session_state.pop("result", None)
    if not question.strip():
        st.warning("질문을 입력하세요.")
        st.stop()
    with st.spinner("강의자료를 확인하는 중"):
        try:
            response = httpx.post(
                f"{API_URL}/ask",
                json={"question": question, "provider": provider},
                headers={"X-RAG-API-Key": os.getenv("RAG_API_KEY", "")},
                timeout=60,
            )
            if response.status_code in (400, 401, 502, 503):
                st.error(response.json()["detail"])
            else:
                response.raise_for_status()
                st.session_state.result = response.json()
        except (httpx.HTTPError, ValueError):
            st.error("답변을 가져오지 못했습니다. 잠시 후 다시 시도하세요.")

if result := st.session_state.get("result"):
    st.subheader("답변")
    st.text(result["answer"])
    if result["citations"]:
        st.subheader("출처")
        for source in result["citations"]:
            label = f'[{source["id"]}] {source["document"]} · {source["page"]}쪽'
            with st.expander(label):
                st.text(source["quote"])
                if source["document"] == "course-notes.pdf":
                    st.link_button("PDF에서 보기", f'{API_URL}/sample#page={source["page"]}')
    with st.expander("검색 및 응답 기록"):
        st.json(result["trace"])