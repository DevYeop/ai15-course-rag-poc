# 문서 등록과 질문 흐름

## 샘플 PDF 열기

```mermaid
flowchart LR
    A["Streamlit · 실습용 PDF 열기"] --> B["FastAPI · GET /sample"]
    B --> C["samples/course-notes.pdf"]
    C --> D["브라우저에서 PDF 표시"]
```

## 새 PDF를 검색에 추가하기

```mermaid
flowchart LR
    A["새 PDF"] -->|"python -m ingest 파일경로"| B["OpenAI · 페이지별 글자 추출"]
    B --> C["텍스트를 조각으로 나누기"]
    C --> D["OpenAI · 조각 임베딩"]
    D --> E[("Neon PostgreSQL + pgvector")]
```

Neon에는 파일명, 페이지 번호, 텍스트 조각, 임베딩을 저장합니다. `samples/`에 복사한 PDF도 `ingest`를 실행해야 검색에 들어갑니다.

## 질문하기

```mermaid
flowchart TB
    A["Streamlit · 질문하기"] --> B["FastAPI · POST /ask"]
    B --> C{"RAG_MODE"}
    C -->|demo| D["course-notes.json에서 키워드 검색"]
    D --> E["가장 관련 있는 샘플 구절 인용"]
    C -->|live| F["OpenAI · 질문 임베딩"]
    F --> G["Neon pgvector · 가까운 조각 검색"]
    G --> H["OpenAI 또는 Claude · 근거로 답변 작성"]
    E --> I["인용 확인 · 근거가 없으면 답변 보류"]
    H --> I
    I --> J["Streamlit · 답변과 출처 표시"]
    I -.-> K["검색 및 응답 기록"]
```

문서와 질문을 임베딩할 때 같은 모델을 씁니다. 트레이싱 화면에는 요청 ID, 검색된 페이지, 임베딩·검색·답변 소요 시간, 인용 확인 결과가 나옵니다.
