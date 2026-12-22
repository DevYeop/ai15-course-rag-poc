"""Check retrieval, citation and abstention on the synthetic course notes."""

import argparse
import os
import sys

import httpx

from rag import NO_ANSWER, ask

CASES = (
    ("청크 하나의 최대 글자 수와 겹침은?", 1, ("600", "80")),
    ("임베딩 벡터는 몇 차원인가요?", 2, ("1536",)),
    ("출처로 표시하는 원문 구절은?", 3, ("원문", "페이지")),
    ("제주공항에서 서울로 가는 마지막 항공편은 언제인가요?", None, ()),
)


def evaluate(run):
    failures = 0
    for question, page, terms in CASES:
        result = run(question)
        trace = result["trace"]
        if page is None:
            checks = {
                "abstain": result["answer"] == NO_ANSWER and not result["citations"],
                "validation": trace["citation_validation"] == "abstained",
            }
        else:
            checks = {
                "retrieval": page in {candidate["page"] for candidate in trace["retrieved"]},
                "citation": page in {source["page"] for source in result["citations"]},
                "answer": all(term in result["answer"] for term in terms),
                "validation": trace["citation_validation"] == "passed",
            }
        failed = [name for name, passed in checks.items() if not passed]
        failures += bool(failed)
        status = ", ".join(failed) if failed else "OK"
        print(f'{question} · {status} · {trace["mode"]}/{trace["provider"]} · {trace["request_id"]}')
    print(f"{len(CASES) - failures}/{len(CASES)} 통과")
    return int(bool(failures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", help="FastAPI base URL. Omit for the key-free demo.")
    parser.add_argument("--provider", choices=["demo", "openai", "claude"])
    args = parser.parse_args()
    if not args.url:
        if args.provider not in (None, "demo"):
            parser.error("--provider openai/claude requires --url.")
        os.environ["RAG_MODE"] = "demo"
        return evaluate(lambda question: ask(question, "demo"))

    with httpx.Client(
        base_url=args.url,
        headers={"X-RAG-API-Key": os.getenv("RAG_API_KEY", "")},
        timeout=60,
    ) as client:
        def query(question):
            result = client.post("/ask", json={"question": question, "provider": args.provider})
            result.raise_for_status()
            return result.json()

        try:
            return evaluate(query)
        except httpx.HTTPError as error:
            print(f"평가 요청 실패 ({type(error).__name__})", file=sys.stderr)
            return 1


if __name__ == "__main__":
    sys.exit(main())