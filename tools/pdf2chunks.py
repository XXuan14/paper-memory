#!/usr/bin/env python3
"""PDF → 段落 chunks（每段一個可引用的 id，例如 p3-c2）。

用法：
    python tools/pdf2chunks.py papers/<slug>/paper.pdf --slug <slug>

輸出（都放在 papers/<slug>/）：
    chunks.jsonl   每行一個 {"id","page","text"}，是所有引用的唯一來源
    fulltext.md    給 AI 從頭讀的全文，每段前面標 [p3-c2]
    meta.json      頁數與 PDF metadata
"""
import argparse
import json
import re
import unicodedata
from pathlib import Path

import fitz  # PyMuPDF

MIN_CHARS = 80      # 太短的 block（標題、頁碼）併到下一段
MAX_CHARS = 1400    # 太長的段落依句子切開


def clean(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)          # ﬁ → fi 等連字
    text = re.sub(r"(\w)-\n(\w)", r"\1-\2", text)       # 行尾連字號：保留（English-to-German），check.py 比對時忽略連字號
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def split_long(text: str) -> list[str]:
    if len(text) <= MAX_CHARS:
        return [text]
    parts, buf = [], ""
    for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z(\[])", text):
        if buf and len(buf) + len(sent) > MAX_CHARS * 0.7:
            parts.append(buf.strip())
            buf = ""
        buf += sent + " "
    if buf.strip():
        parts.append(buf.strip())
    return parts


def page_paragraphs(page) -> list[str]:
    blocks = [b for b in page.get_text("blocks", sort=True) if b[6] == 0]
    paras, pending = [], ""
    for b in blocks:
        text = clean(b[4])
        if not text or re.fullmatch(r"\d{1,3}", text):   # 空白或頁碼
            continue
        text = (pending + " " + text).strip() if pending else text
        if len(text) < MIN_CHARS:
            pending = text
            continue
        pending = ""
        paras.extend(split_long(text))
    if pending:
        if paras:
            paras[-1] = paras[-1] + " " + pending
        else:
            paras.append(pending)
    return paras


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--slug", required=True, help="例如 rag-2020（小寫、作者無關、加年份）")
    ap.add_argument("--out", type=Path, default=None, help="輸出資料夾，預設 papers/<slug>/")
    args = ap.parse_args()

    out = args.out or Path("papers") / args.slug
    out.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(args.pdf)

    chunks = []
    for pno, page in enumerate(doc, start=1):
        for cno, text in enumerate(page_paragraphs(page), start=1):
            chunks.append({"id": f"p{pno}-c{cno}", "page": pno, "text": text})

    with open(out / "chunks.jsonl", "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    lines = [f"# {args.slug} — fulltext（引用請用方括號內的 id）", ""]
    page = 0
    for c in chunks:
        if c["page"] != page:
            page = c["page"]
            lines += [f"## Page {page}", ""]
        lines += [f"[{c['id']}] {c['text']}", ""]
    (out / "fulltext.md").write_text("\n".join(lines), encoding="utf-8")

    meta = {"slug": args.slug, "pages": doc.page_count, "chunks": len(chunks),
            "pdf_metadata": {k: v for k, v in (doc.metadata or {}).items() if v}}
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✓ {args.slug}: {doc.page_count} pages → {len(chunks)} chunks → {out}/chunks.jsonl, fulltext.md")


if __name__ == "__main__":
    main()
