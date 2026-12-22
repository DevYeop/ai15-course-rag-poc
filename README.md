# 강의자료 Q&A · RAG 실습

강의자료에 질문하면 답변과 출처가 나오는 PoC입니다. 검색 결과와 답변을 함께 보면서 오류가 생긴 단계를 찾습니다.

- [교안과 Mermaid 원본](docs/)
- [장표별 Mermaid 원본](docs/diagrams/)
- [Vercel API 문서](https://ai15-course-rag-poc.vercel.app/docs)
- [개념별 장표](docs/lesson.html)

## 구성

| 역할 | 도구 |
| --- | --- |
| 질문 입력과 답변 표시 | Streamlit |
| HTTP 요청 처리 | FastAPI · Vercel |
| PDF 텍스트 추출과 임베딩 | OpenAI Python SDK · text-embedding-3-small |
| 문서와 벡터 저장 및 검색 | Neon PostgreSQL · pgvector |
| 답변 생성 | OpenAI, 선택적으로 Claude |
| 단계별 추적과 평가 | 질문·검색 근거·답변 비교 |

## 로컬 실행

Python 3.11 이상을 사용합니다. 기본 데모는 API 키 없이 합성 자료로 실행합니다. 실제 Neon 검색과 모델 호출은 실서비스 설정을 켜면 실행합니다.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt -r requirements-streamlit.txt
.\.venv\Scripts\python -m uvicorn app:app --port 8000
```

두 번째 터미널에서 `.\.venv\Scripts\python -m streamlit run streamlit_app.py`를 실행합니다.

### macOS

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -r requirements-streamlit.txt
.venv/bin/python -m uvicorn app:app --port 8000
```

두 번째 터미널에서 `.venv/bin/python -m streamlit run streamlit_app.py`를 실행합니다.

Swagger는 [localhost:8000/docs](http://127.0.0.1:8000/docs)에서 열고, 평가 스크립트는 가상환경 Python으로 `python -m evaluate`를 실행합니다.

## Neon 및 모델 연결

1. `.env.example`을 참고해 백엔드에 `RAG_MODE=live`, `DATABASE_URL`, `OPENAI_API_KEY`, `RAG_API_KEY`를 설정합니다. Claude 답변 실습에는 `ANTHROPIC_API_KEY`도 설정합니다.
2. Neon SQL Editor에서 `schema.sql`을 실행합니다. 로컬에서 `python -m ingest samples/course-notes.pdf`로 샘플을 등록합니다.
3. FastAPI를 Vercel에 배포하고 Streamlit의 `API_BASE_URL`을 배포 주소로 바꿉니다. Streamlit 서버에는 백엔드 접근 키를 설정합니다.

OpenAI·Anthropic·Neon 연결 정보는 서버 설정에서 관리합니다.
