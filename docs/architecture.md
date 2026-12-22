# 문서 등록과 질문 흐름

```mermaid
flowchart LR
  PDF[스캔 PDF] --> OCR[OpenAI로 페이지 텍스트 읽기]
  OCR --> P[페이지 번호를 붙여 조각내기]
  P --> E[OpenAI 임베딩]
  E --> DB[(Neon PostgreSQL + pgvector)]
```

```mermaid
flowchart LR
  U[Streamlit 질문 입력] --> A[FastAPI /ask]
  A --> E[질문을 OpenAI로 임베딩]
  E --> S[Neon에서 가까운 문서 조각 검색]
  S --> G[근거를 넣어 답변 생성]
  G --> V[답변과 출처를 반환]
  V --> U
  S -.-> T[트레이싱과 Eval]
  G -.-> T
```

문서 임베딩과 질문 임베딩에 같은 모델을 씁니다. 트레이싱에서는 들어온 값과 각 단계에서 나온 값을 확인하고, Eval에서는 미리 만든 질문과 기대 결과를 비교합니다.

