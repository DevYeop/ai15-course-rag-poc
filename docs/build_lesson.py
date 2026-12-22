"""Build the RAG classroom deck."""
import argparse
from pathlib import Path

from build_and_copy import copy_for_publish
from deck_engine import Deck, flow, line

CHAPTERS = {
    "intro": "01 · 완성 화면부터 보기",
    "ingest": "02 · 문서를 검색할 수 있게 준비하기",
    "search": "03 · 질문에서 답변까지",
    "ops": "04 · 실패를 찾고 개선하기",
}

SLIDES = [
    ("intro", "오늘만들것", "강의자료에 질문하면 답과 출처가 나옵니다", "질문만 하는 교육생과 답의 근거를 확인하는 운영자, 두 사람의 화면을 생각해 봅니다.", "지난 시간의 API에 검색과 답변 단계를 붙입니다."),
    ("intro", "Streamlit", "Streamlit은 질문을 받고 답을 보여주는 화면입니다", "채팅 입력을 받으면 FastAPI에 요청을 보냅니다. 돌아온 답과 출처를 화면에 그립니다.", "입력창과 출력 화면의 역할을 구분합니다."),
    ("intro", "FastAPI", "FastAPI는 질문을 받아 처리 흐름을 시작합니다", "POST /ask로 질문을 받은 뒤 검색과 답변 생성을 실행하고 결과를 JSON으로 돌려줍니다.", "먼저 Swagger에서 요청과 응답을 확인합니다."),
    ("ingest", "OCR", "스캔 PDF의 글자를 텍스트로 뽑습니다", "사진처럼 스캔된 페이지를 OpenAI 모델에 보내 글자를 읽습니다. 페이지 번호도 함께 기록합니다.", "스캔 페이지와 추출 텍스트를 비교합니다."),
    ("ingest", "청킹", "긴 문서를 검색할 수 있는 크기로 나눕니다", "문서를 조각으로 나누고 문서명과 페이지 번호를 붙입니다. 이 정보는 나중에 출처가 됩니다.", "출처가 없어지면 확인이 어려운 이유를 묻습니다."),
    ("ingest", "임베딩", "임베딩은 텍스트를 숫자 벡터로 바꿉니다", "문서 조각과 질문을 같은 OpenAI 모델로 변환하면 벡터 사이 거리를 비교할 수 있습니다.", "text-embedding-3-small의 기본 출력은 1536차원입니다."),
    ("ingest", "PostgreSQL", "PostgreSQL은 문서 조각과 페이지를 보관합니다", "한 행에 텍스트, 페이지 번호, 임베딩을 저장합니다. SQL로 문서 범위를 제한할 수 있습니다.", "어제 SQLite의 행과 열에서 이어갑니다."),
    ("ingest", "Neon", "Neon은 클라우드에서 쓰는 PostgreSQL입니다", "FastAPI 서버가 Neon의 연결 주소로 접속해서 데이터를 읽습니다.", "화면에는 DB 연결 정보를 넣지 않습니다."),
    ("ingest", "벡터DB", "벡터 검색은 질문과 가까운 문서 조각을 찾습니다", "문서와 질문의 벡터를 비교해 가까운 조각부터 가져옵니다.", "검색 순위와 답변의 정확도는 따로 봅니다."),
    ("ingest", "pgvector", "pgvector를 붙이면 PostgreSQL에서 벡터를 검색합니다", "vector 열에 임베딩을 담고, 코사인 거리로 결과를 정렬합니다.", "Neon SQL Editor에서 확장과 테이블을 확인합니다."),
    ("search", "RAG", "RAG는 찾은 강의자료를 답변에 넣습니다", "먼저 관련 조각을 찾고, 모델에 질문과 근거를 함께 보냅니다.", "자료에 답이 없는 질문도 시험합니다."),
    ("search", "노드", "노드는 워크플로에서 한 가지 일을 맡습니다", "질문 임베딩, 근거 검색, 답변 생성, 검증을 단계로 나눕니다. PoC에서는 Python 함수로 실행하고, LangGraph로 옮기는 과정은 확장 실습에서 다룹니다.", "현재 PoC는 Python 함수로 실행합니다. LangGraph로 옮기는 것은 확장 실습입니다."),
    ("search", "상태와분기", "찾은 근거를 다음 노드에 넘깁니다", "질문·검색 결과·답변을 상태에 기록합니다. 근거가 없는 경우 답변을 보류하는 경로를 그려 봅니다.", "재검색은 강의에서 추가할 수 있는 분기입니다."),
    ("search", "도구호출", "모델이 검색 도구 호출을 요청할 수 있습니다", "지금은 서버가 검색을 시작합니다. 확장 실습에서는 모델이 검색어를 정하고 앱에 도구 실행을 요청합니다.", "직접 호출형 검색과 비교해 봅니다."),
    ("search", "메모리", "메모리는 새 채팅에서도 복습 기록을 이어줍니다", "교육생이 기억해 달라고 한 복습 주제를 저장하면, 이후 채팅에서 그 기록을 가져올 수 있습니다.", "Claude Memory Tool과 Neon 저장 연습은 확장 실습입니다."),
    ("ops", "트레이싱", "트레이싱으로 어느 단계에서 틀렸는지 봅니다", "원래 질문, 검색한 페이지, 최종 답변을 순서대로 확인합니다.", "검색이 틀린 경우와 답변이 근거를 잘못 해석한 경우를 비교합니다."),
    ("ops", "Eval", "같은 질문으로 수정 전후를 비교합니다", "질문과 기대 결과를 미리 정합니다. 답변 내용과 출처를 각각 확인합니다.", "검색 방식을 바꾼 뒤 같은 질문을 다시 실행합니다."),
    ("ops", "Vercel", "Vercel에 올린 FastAPI를 Streamlit이 호출합니다", "Streamlit에는 API 주소를, FastAPI에는 모델 키와 Neon 연결 정보를 설정합니다.", "공개 API와 로컬 화면을 연결해 한 번 호출합니다."),
]

def build(output):
    deck = Deck(title="강의자료 Q&A 만들기", label="RAG 실습", chapters=CHAPTERS, storage_key="ai15-course-rag-20261222")
    for i,(chapter,filename,title,body,note) in enumerate(SLIDES,1):
        content = line(body)
        if filename == "오늘만들것":
            content += flow(deck.tile("질문", "FastAPI에서 요청을 받습니다"), deck.tile("검색", "Neon에서 문서 조각을 찾습니다"), deck.tile("답변", "Streamlit에 출처와 함께 표시합니다"), label="질문에서 근거 있는 답변까지") + line("개념도 (수치 아님)")
        if filename == "노드":
            content += flow(deck.tile("검색", "질문 → 문서 조각"), deck.tile("생성", "문서 조각 → 답변"), deck.tile("검증", "답변 → 검증 결과"), label="노드별 입력과 출력") + line("개념도 (수치 아님)")
        deck.slide(chapter, f"{i:02d} {filename}.md", title, content, note=note)
    return deck.write(output)

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--publish-dir",type=Path,required=True)
    args=parser.parse_args()
    build(args.output)
    copy_for_publish(args.output,args.publish_dir)
