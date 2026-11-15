#!/usr/bin/env python3
"""BM25 檢索：在某篇論文的 chunks 裡找出處（NotebookLM 式引用的來源）。

用法：
    python tools/retrieve.py <slug> "non-parametric memory" -k 5
    python tools/retrieve.py <slug> --id p3-c2          # 直接看某個 chunk 全文
    python tools/retrieve.py <slug> "query" --json      # 給程式用

查詢請用論文的語言（多半是英文）。回傳的 id 就是寫 memory 時的引用 id。
"""
import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path

STOP = set("""a an the of to in on for and or is are was were be been by with as at from that this
these those it its we our their they which can not no but into than then such using use used via
has have had also more most may will would should each other both only one two""".split())


def tokenize(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP and len(t) > 1]


def load_chunks(slug: str) -> list[dict]:
    path = Path("papers") / slug / "chunks.jsonl"
    if not path.exists():
        raise SystemExit(f"找不到 {path}，請先跑 tools/pdf2chunks.py")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def bm25(chunks: list[dict], query: str, k1: float = 1.5, b: float = 0.75) -> list[tuple[float, dict]]:
    docs = [tokenize(c["text"]) for c in chunks]
    n = len(docs)
    avgdl = sum(map(len, docs)) / max(n, 1)
    df = Counter(t for d in docs for t in set(d))
    q = tokenize(query)
    scored = []
    for c, d in zip(chunks, docs):
        tf = Counter(d)
        s = 0.0
        for t in q:
            if t not in tf:
                continue
            idf = math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5))
            s += idf * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * len(d) / avgdl))
        if s > 0:
            scored.append((s, c))
    return sorted(scored, key=lambda x: -x[0])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("query", nargs="?", default="")
    ap.add_argument("-k", type=int, default=5)
    ap.add_argument("--id", help="直接印出某個 chunk")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    chunks = load_chunks(args.slug)
    if args.id:
        hit = next((c for c in chunks if c["id"] == args.id), None)
        if not hit:
            raise SystemExit(f"沒有 {args.id}")
        print(json.dumps(hit, ensure_ascii=False, indent=2) if args.json else f"[{hit['id']}] p.{hit['page']}\n{hit['text']}")
        return
    if not args.query:
        raise SystemExit("請給 query 或 --id")

    results = bm25(chunks, args.query)[: args.k]
    if args.json:
        print(json.dumps([{"score": round(s, 3), **c} for s, c in results], ensure_ascii=False, indent=2))
        return
    for rank, (s, c) in enumerate(results, 1):
        snippet = c["text"] if len(c["text"]) < 360 else c["text"][:360] + " …"
        print(f"#{rank} [{c['id']}] p.{c['page']}  score={s:.2f}\n   {snippet}\n")


if __name__ == "__main__":
    main()
