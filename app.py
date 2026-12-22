"""FastAPI entry point for the deployed API and the local course demo."""

import json
import os
from secrets import compare_digest
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
import httpx
from openai import OpenAIError
import psycopg
from pydantic import BaseModel, StringConstraints

from rag import ROOT, SAMPLE_PDF, Provider, ask, mode, providers

app = FastAPI(title="강의자료 Q&A")


class Question(BaseModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=800)]
    provider: Provider | None = None


@app.get("/", include_in_schema=False)
def index():
    return RedirectResponse(os.getenv("STREAMLIT_URL") or "/lesson")


@app.get("/health")
def health():
    available = providers()
    return {"mode": mode(), "ready": bool(available), "providers": available}


@app.get("/sample", include_in_schema=False)
def sample():
    return FileResponse(SAMPLE_PDF, media_type="application/pdf",
                        filename=SAMPLE_PDF.name, content_disposition_type="inline")


@app.get("/lesson", include_in_schema=False)
def lesson():
    return FileResponse(ROOT / "docs" / "lesson.html", media_type="text/html")


@app.post("/ask")
def answer(body: Question, x_rag_api_key: Annotated[str | None, Header()] = None):
    available = providers()
    if not available:
        raise HTTPException(503, "서버에 모델과 데이터베이스 연결 설정이 필요합니다.")
    if mode() == "live" and not compare_digest(
        (x_rag_api_key or "").encode(), os.environ["RAG_API_KEY"].encode()
    ):
        raise HTTPException(401, "실서비스 API 키를 확인하세요.")
    provider = body.provider or available[0]
    if provider not in available:
        raise HTTPException(400, "이 서버에서 사용할 수 있는 답변 모델을 선택하세요.")
    try:
        result = ask(body.question, provider)
    except (OpenAIError, httpx.HTTPError, psycopg.Error, ValueError, KeyError) as error:
        print(json.dumps({"event": "ask_failed", "kind": type(error).__name__}), flush=True)
        raise HTTPException(502, "모델 또는 검색 서버에 연결하지 못했습니다.") from None
    print(json.dumps({"event": "ask", **result["trace"]}, ensure_ascii=False), flush=True)
    return result
