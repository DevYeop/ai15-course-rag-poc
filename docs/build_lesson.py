import argparse, base64, html, json
from pathlib import Path
from deck_engine import Deck
from build_and_copy import copy_for_publish

ROOT = Path(__file__).parent
SLIDES = json.loads((ROOT / "diagrams.json").read_text(encoding="utf-8-sig"))
CHAPTERS = {"overview":"01 · 전체 흐름", "ingest":"02 · 문서 등록과 검색", "agent":"03 · 노드와 확장", "ops":"04 · 검증과 배포"}

def build(output):
    deck = Deck(title="강의자료 Q&A · 그림으로 보기", label="RAG 실습", chapters=CHAPTERS, storage_key="ai15-course-rag-diagrams")
    for i, (chapter, name, title) in enumerate(SLIDES, 1):
        svg = (ROOT / "diagrams" / f"{i:02d}.svg").read_bytes()
        data = base64.b64encode(svg).decode("ascii")
        picture = f'<img alt="{html.escape(title)}" src="data:image/svg+xml;base64,{data}" style="display:block;width:100%;height:min(56vh,480px);object-fit:contain;object-position:left center">'
        deck.slide(chapter, f"{i:02d} {name}.md", title, picture)
    deck.write(output)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--publish-dir", type=Path, required=True)
    args = parser.parse_args()
    build(args.output)
    copy_for_publish(args.output, args.publish_dir)
