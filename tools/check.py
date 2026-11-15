#!/usr/bin/env python3
"""規格驗證：memory（CLAUDE.md §4）與導讀簡報（§5）是否符合規格。

用法：
    python tools/check.py rag-2020
    python tools/check.py --all

error 必須修到 0；warning 盡量處理。
"""
import argparse
import json
import re
import sys
from html.parser import HTMLParser

from common import DOCS, VAULT, is_verbatim, load_chunks, read_note, unlink

REQUIRED_FM = ["title", "short", "slug", "aliases", "authors", "year", "venue", "arxiv", "mode",
               "read_date", "oneliner", "tags", "concepts", "builds_on", "related"]
SECTIONS = ["## 🎯 Core Idea", "## 🔬 Research Method", "## 📖 Story Line", "## 💡 Takeaway",
            "## 🏆 Contribution", "## 📄 原文關鍵段落", "## 💬 討論紀錄", "## 🔗 知識關聯"]
MUST_CITE = SECTIONS[:5]
SLIDES = ["cover", "roadmap", "core", "method", "story", "takeaway", "contribution",
          "quotes", "dialogue", "links", "end"]
OPTIONAL_SLIDES = {"method-2", "extra"}
QUOTE_RE = re.compile(r'^>\s*"(.+)"\s*\^(p\d+-c\d+)\s*$', re.M)
REF_RE = re.compile(r"\[\[#\^(p\d+-c\d+)(?:\|[^\]]*)?\]\]")
CJK = re.compile(r"[　-鿿＀-￯]")


class Report:
    def __init__(self, slug):
        self.slug, self.errors, self.warnings = slug, [], []

    def err(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)


def section_bodies(body: str) -> dict[str, str]:
    parts = re.split(r"^(## .+)$", body, flags=re.M)
    return {parts[i].strip(): parts[i + 1] for i in range(1, len(parts) - 1, 2)}


def check_memory(slug: str, chunks: dict, r: Report) -> list[str]:
    path = VAULT / "papers" / f"{slug}.md"
    if not path.exists():
        r.err(f"找不到 memory：{path.relative_to(VAULT.parent)}")
        return []
    fm, body = read_note(path)
    for k in REQUIRED_FM:
        if k not in fm or fm[k] is None:
            r.err(f"memory frontmatter 缺少 `{k}`")
    if fm.get("slug") != slug:
        r.err(f"frontmatter slug={fm.get('slug')!r} 與檔名 {slug!r} 不符")
    if fm.get("mode") not in ("learn", "assist"):
        r.err("mode 必須是 learn 或 assist")
    if len(str(fm.get("oneliner", ""))) > 60:
        r.warn("oneliner 超過 60 字")

    heads = [h.strip() for h in re.findall(r"^## .+$", body, re.M)]
    if [h for h in heads if h in SECTIONS] != SECTIONS:
        missing = [s for s in SECTIONS if s not in heads]
        r.err(f"章節缺漏或順序錯誤（缺：{missing or '無，順序錯'}）")

    secs = section_bodies(body)
    qsec = secs.get("## 📄 原文關鍵段落", "")
    key_part, _, extra_part = qsec.partition("### 📎")
    quotes = QUOTE_RE.findall(key_part)
    if not 3 <= len(quotes) <= 5:
        r.err(f"原文關鍵段落需要 3–5 段，目前 {len(quotes)} 段（格式：> \"引文\" ^p3-c2）")
    for text, cid in quotes + QUOTE_RE.findall(extra_part):
        if cid not in chunks:
            r.err(f"memory 引文 ^{cid} 不存在於 chunks.jsonl")
        elif not is_verbatim(text, chunks[cid]["text"]):
            r.err(f"memory 引文 ^{cid} 不是逐字引用：{text[:60]}…")

    block_ids = set(re.findall(r"\^(p\d+-c\d+)\s*$", body, re.M))
    for ref in set(REF_RE.findall(body)):
        if ref not in block_ids:
            r.err(f"[[#^{ref}]] 指向不存在的 block（請在原文關鍵段落加上 ^{ref}）")
    for s in MUST_CITE:
        if s in secs and not REF_RE.search(secs[s]):
            r.err(f"{s} 沒有任何引用 [[#^id|p.X]]")

    if "模式：" not in secs.get("## 💬 討論紀錄", ""):
        r.err("討論紀錄第一行需註明模式（> 模式：assist（直接輔助）· 日期）")

    for c in fm.get("concepts") or []:
        name = unlink(c)
        cpath = VAULT / "concepts" / f"{name}.md"
        if not cpath.exists():
            r.err(f"概念 stub 不存在：vault/concepts/{name}.md")
        elif f"[[{slug}]]" not in cpath.read_text(encoding="utf-8"):
            r.err(f"概念 {name} 的「出現於」沒有列出 [[{slug}]]")
    for key in ("builds_on", "related"):
        for p in fm.get(key) or []:
            if not (VAULT / "papers" / f"{unlink(p)}.md").exists():
                r.warn(f"{key} 指向的論文 {unlink(p)} 還不在 vault/papers/")
    return [cid for _, cid in quotes]


VOID = {"br", "img", "hr", "input", "meta", "link", "wbr", "source"}


class DeckParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.slides, self.cur, self.cites, self.qts = [], None, [], []
        self.qt_texts = []   # [(id, 顯示文字)]
        self.qt = None       # 目前所在的 .qt：{"id","text","depth","mute"}
        self.skip = 0        # 在 svg/script/style 內不計字數
        self.inline_styles = 0
        self.svg = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        if tag == "svg":
            self.svg += 1
        if "style" in a and not self.svg:
            self.inline_styles += 1
        if tag in ("svg", "script", "style"):
            self.skip += 1
        if tag == "section" and "slide" in cls:
            self.cur = {"sec": a.get("data-sec"), "active": "active" in cls, "text": ""}
            self.slides.append(self.cur)
        if "cite" in cls:
            self.cites.append(a.get("data-ref"))
        if tag in VOID:
            return
        if self.qt is not None:
            self.qt["depth"] += 1
            if self.qt["mute"] is None and ({"src", "zh"} & set(cls)):
                self.qt["mute"] = self.qt["depth"]
        elif "qt" in cls and a.get("data-id"):
            self.qts.append(a.get("data-id"))
            self.qt = {"id": a.get("data-id"), "text": "", "depth": 0, "mute": None}

    def handle_endtag(self, tag):
        if tag in ("svg", "script", "style"):
            self.skip = max(0, self.skip - 1)
        if tag == "svg":
            self.svg = max(0, self.svg - 1)
        if tag == "section":
            self.cur = None
        if self.qt is not None and tag not in VOID:
            if self.qt["depth"] == 0:
                self.qt_texts.append((self.qt["id"], self.qt["text"]))
                self.qt = None
            else:
                if self.qt["mute"] == self.qt["depth"]:
                    self.qt["mute"] = None
                self.qt["depth"] -= 1

    def handle_data(self, data):
        if self.qt is not None and self.qt["mute"] is None:
            self.qt["text"] += data
        if self.cur is not None and not self.skip:
            self.cur["text"] += data


def weight(text: str) -> float:
    """粗估版面份量：中文 1 字 = 1，其他非空白字元 = 0.5。"""
    cjk = len(CJK.findall(text))
    other = len(re.sub(r"\s", "", text)) - cjk
    return cjk + other * 0.5


def check_page(slug: str, chunks: dict, memory_quote_ids: list[str], r: Report) -> None:
    path = DOCS / "papers" / slug / "index.html"
    if not path.exists():
        r.err(f"找不到簡報：docs/papers/{slug}/index.html")
        return
    html = path.read_text(encoding="utf-8")
    p = DeckParser()
    p.feed(html)

    secs = [s["sec"] for s in p.slides]
    if None in secs:
        r.err("有 slide 沒有 data-sec")
    core = [s for s in secs if s in SLIDES]
    if core != SLIDES:
        r.err(f"必要 slide 缺漏或順序錯誤：目前 {core}")
    extras = [s for s in secs if s not in SLIDES]
    bad = [s for s in extras if s not in OPTIONAL_SLIDES]
    if bad:
        r.err(f"不認得的 data-sec：{bad}（只允許 {sorted(OPTIONAL_SLIDES)}）")
    if len(extras) > 2:
        r.warn(f"額外 slide 超過 2 張：{extras}")
    if not p.slides or not p.slides[0]["active"]:
        r.err("第一張 slide 要加 class active")

    m = re.search(r'<script type="application/json" id="sources">(.*?)</script>', html, re.S)
    sources = {}
    if not m:
        r.err("缺少 <script type=\"application/json\" id=\"sources\">")
    else:
        try:
            sources = json.loads(m.group(1))
        except json.JSONDecodeError as e:
            r.err(f"sources 不是合法 JSON：{e}")
    for cid, s in sources.items():
        if cid not in chunks:
            r.err(f"sources 的 {cid} 不存在於 chunks.jsonl")
            continue
        if s.get("page") != chunks[cid]["page"]:
            r.err(f"sources 的 {cid} 頁碼 {s.get('page')} ≠ {chunks[cid]['page']}")
        if not is_verbatim(s.get("text", ""), chunks[cid]["text"]):
            r.err(f"sources 的 {cid} 不是逐字引用：{s.get('text', '')[:60]}…")
        if len(s.get("text", "")) > 400:
            r.warn(f"sources 的 {cid} 超過 400 字元")
    for cid, shown in p.qt_texts:
        if cid in chunks and not is_verbatim(shown.strip(), chunks[cid]["text"]):
            r.err(f"頁面上 .qt[{cid}] 顯示的引文不是逐字：{shown.strip()[:60]}…")
    for cid in set(p.cites) | set(p.qts):
        if cid not in sources:
            r.err(f"頁面引用了 {cid}，但 sources 沒有它")
    for cid in memory_quote_ids:
        if cid not in sources:
            r.err(f"memory 的原文關鍵段落 {cid} 沒有出現在頁面 sources")
    if not p.cites:
        r.err("頁面沒有任何 .cite 引用 chip")

    if p.inline_styles:
        r.warn(f"有 {p.inline_styles} 個 inline style=（SVG 以外），請改用 deck.css 的 class")
    for k, s in enumerate(p.slides, 1):
        budget = 900 if s["sec"] == "quotes" else 260
        w = weight(s["text"])
        if w > budget:
            r.warn(f"第 {k} 張（{s['sec']}）文字份量 {w:.0f} > {budget}，可能溢出")


def run(slug: str) -> Report:
    r = Report(slug)
    chunks = load_chunks(slug)
    if not chunks:
        r.err(f"找不到 papers/{slug}/chunks.jsonl（先跑 tools/pdf2chunks.py）")
    qids = check_memory(slug, chunks, r)
    check_page(slug, chunks, qids, r)
    return r


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    slugs = sorted(p.stem for p in (VAULT / "papers").glob("*.md")) if args.all else [args.slug]
    if not slugs or slugs == [None]:
        ap.error("請給 slug 或 --all")

    total = 0
    for slug in slugs:
        r = run(slug)
        total += len(r.errors)
        print(f"\n■ {slug}: {len(r.errors)} error, {len(r.warnings)} warning")
        for e in r.errors:
            print(f"  ✗ {e}")
        for w in r.warnings:
            print(f"  ⚠ {w}")
    print("\n✓ 全部通過" if total == 0 else f"\n✗ 共 {total} 個 error")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
