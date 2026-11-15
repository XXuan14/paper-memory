#!/usr/bin/env python3
"""自動填好導讀簡報的 <script type="application/json" id="sources">。

用法：
    python tools/sources.py <slug>

掃描 docs/papers/<slug>/index.html 裡所有 .cite[data-ref] 與 .qt[data-id]：
- 引文優先取自 memory（vault/papers/<slug>.md）的 block 引文（已經人工挑過、逐字驗證）；
- memory 沒有的 id 就取 chunk 原文（超過 400 字元截斷並加 …）。
接著把 memory「原文關鍵段落」的 id 也補進去，最後就地改寫 sources 區塊。
"""
import argparse
import json
import re

from common import DOCS, VAULT, load_chunks, read_note

QUOTE_RE = re.compile(r'^>\s*"(.+)"\s*\^(p\d+-c\d+)\s*$', re.M)
ID_RE = re.compile(r'data-(?:ref|id)="(p\d+-c\d+)"')
BLOCK_RE = re.compile(r'(<script type="application/json" id="sources">)(.*?)(</script>)', re.S)


def clip(text: str, limit: int = 400) -> str:
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0] + " …"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    args = ap.parse_args()

    page = DOCS / "papers" / args.slug / "index.html"
    html = page.read_text(encoding="utf-8")
    _, body = read_note(VAULT / "papers" / f"{args.slug}.md")
    memo = {cid: text for text, cid in QUOTE_RE.findall(body)}
    key_part = body.split("## 📄 原文關鍵段落", 1)[-1].split("### 📎", 1)[0].split("\n## ", 1)[0]
    key_ids = [cid for _, cid in QUOTE_RE.findall(key_part)]
    chunks = load_chunks(args.slug)

    ids = list(dict.fromkeys(ID_RE.findall(BLOCK_RE.sub("", html)) + key_ids))
    missing = [i for i in ids if i not in chunks]
    if missing:
        raise SystemExit(f"這些 id 不在 chunks.jsonl：{missing}")
    sources = {i: {"page": chunks[i]["page"], "text": memo.get(i) or clip(chunks[i]["text"])} for i in ids}
    payload = "{\n" + ",\n".join(
        f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in sources.items()) + "\n}"
    payload = payload.replace("</", "<\\/")

    if BLOCK_RE.search(html):
        html = BLOCK_RE.sub(lambda m: m.group(1) + payload + m.group(3), html)
    else:
        html = html.replace('<script src="../../assets/deck.js">',
                            f'<script type="application/json" id="sources">{payload}</script>\n'
                            '<script src="../../assets/deck.js">')
    page.write_text(html, encoding="utf-8")
    from_memo = sum(1 for i in ids if i in memo)
    print(f"✓ {args.slug}: sources 共 {len(ids)} 筆（{from_memo} 筆取自 memory，{len(ids) - from_memo} 筆取自 chunk）")


if __name__ == "__main__":
    main()
