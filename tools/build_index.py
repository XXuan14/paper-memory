#!/usr/bin/env python3
"""從 vault/papers/*.md 的 frontmatter 產生首頁與 Ask Me 資料。

用法：
    python tools/build_index.py

輸出：
    docs/index.html        卡片牆（專案說明 → 論文庫 → Ask Me）
    docs/data/papers.json  每篇論文的 metadata 與連結（Feature 3 的資料基礎）
    docs/.nojekyll
不要手改輸出檔；要改版面請改這支程式或 docs/assets/home.css。
"""
import json
import re
from datetime import date
from html import escape

from common import DOCS, VAULT, read_note, unlink

MODE_LABEL = {"learn": "學習模式", "assist": "直接輔助"}


def slide_count(path) -> int:
    return len(re.findall(r'<section class="slide', path.read_text(encoding="utf-8"))) if path.exists() else 0


def load_papers() -> list[dict]:
    papers = []
    for path in sorted((VAULT / "papers").glob("*.md")):
        fm, _ = read_note(path)
        slug = fm.get("slug") or path.stem
        page = DOCS / "papers" / slug / "index.html"
        papers.append({
            "slug": slug,
            "title": fm.get("title", ""),
            "short": fm.get("short", slug),
            "year": fm.get("year"),
            "venue": fm.get("venue", ""),
            "authors": fm.get("authors") or [],
            "arxiv": fm.get("arxiv", ""),
            "mode": fm.get("mode", ""),
            "read_date": str(fm.get("read_date", "")),
            "oneliner": fm.get("oneliner", ""),
            "tags": [t for t in (fm.get("tags") or []) if t != "paper"],
            "concepts": [unlink(c) for c in fm.get("concepts") or []],
            "builds_on": [unlink(c) for c in fm.get("builds_on") or []],
            "related": [unlink(c) for c in fm.get("related") or []],
            "url": f"papers/{slug}/" if page.exists() else None,
            "slides": slide_count(page),
            "memory": f"vault/papers/{slug}.md",
        })
    return sorted(papers, key=lambda p: (p["year"] or 0, p["slug"]))


def paper_card(p: dict) -> str:
    tags = "".join(f'<span class="tag">{escape(t)}</span>' for t in p["tags"][:3])
    tags += f'<span class="tag mode">{MODE_LABEL.get(p["mode"], p["mode"])}</span>'
    if p["slides"]:
        tags += f'<span class="tag">{p["slides"]} 頁簡報</span>'
    venue = escape(str(p["venue"]).replace(str(p["year"]), "").strip() or str(p["year"]))
    inner = f"""<span class="tape"></span>
<span class="no">{p['year']}・{venue}</span>
<h3>{escape(p['short'])}</h3>
<p class="full">{escape(p['title'])}</p>
<p>{escape(p['oneliner'])}</p>
<div class="tags">{tags}</div>
<span class="go">{'開始導讀 →' if p['url'] else '簡報製作中…'}</span>"""
    if p["url"]:
        return f'<a class="card" href="{p["url"]}">\n{inner}\n</a>'
    return f'<div class="card off">\n{inner}\n</div>'


def lineage(papers: list[dict]) -> str:
    by = {p["slug"]: p for p in papers}
    edges = []
    for p in papers:
        for src in p["builds_on"]:
            a = by.get(src)
            a_name = f"{a['short']} {a['year']}" if a else src
            edges.append(f'<div class="edge"><span class="node">{escape(a_name)}</span>'
                         f'<span class="arrow">──建立在其上──►</span>'
                         f'<span class="node">{escape(p["short"])} {p["year"]}</span></div>')
    return "\n".join(edges) or '<div class="edge muted">還沒有 builds_on 關係</div>'


def render(papers: list[dict]) -> str:
    concepts = {c for p in papers for c in p["concepts"]}
    n_edges = sum(len(p["builds_on"]) for p in papers)
    project = DOCS / "project" / "index.html"
    project_card = f"""<a class="card wide" href="project/">
<span class="tape"></span>
<span class="no">期末專案・說明</span>
<h3>論文導讀 × 個人知識圖譜 Workflow</h3>
<p>這個網站是怎麼來的？用概念圖說明三個模組：陌生論文導讀（學習／直接輔助、附原文出處）→ Obsidian 個人知識庫 → 跨論文知識脈絡（Ask Me）。以及背後的 harness：CLAUDE.md、Skills、七支 Python 小工具。丟進 inbox/ 就能開始導讀。</p>
<div class="tags"><span class="tag">{slide_count(project)} 頁簡報</span><span class="tag">概念圖</span><span class="tag">← → 翻頁</span></div>
<span class="go">看專案說明 →</span>
</a>""" if project.exists() else ""
    cards = "\n\n".join(paper_card(p) for p in papers)

    return f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Paper Memory 論文記憶庫</title>
<meta name="description" content="論文導讀 × 個人知識圖譜：每篇論文的學習 memory，整理成手帳風翻頁簡報。">
<link href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@400;500;700;800&family=Noto+Sans+TC:wght@400;500;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/home.css">
</head><body>
<!-- 由 tools/build_index.py 產生，請勿手改 -->
<div class="wrap">

<header>
<div class="brand">
<span class="logo">🦉</span>
<div class="txt"><b>Paper Memory 論文記憶庫</b><span>READ ・ REMEMBER ・ CONNECT</span></div>
</div>
<div class="hero">
<div>
<h1>把讀過的論文，<br><span class="u">變成</span>自己的知識。</h1>
<p>每一篇論文都先導讀、再整理成 memory：core idea、method、story line、takeaway、contribution，句句附上原文出處，最後收進 Obsidian 知識庫。挑一篇，開始翻吧！</p>
<div class="stats"><span>📄 {len(papers)} 篇論文</span><span>🧩 {len(concepts)} 個概念</span><span>🔗 {n_edges} 條傳承關係</span></div>
</div>
<div class="buddy-wrap"><div class="speech">今天讀哪一篇？</div><div class="big-buddy">🦉</div></div>
</div>
</header>

<section class="sec">
<h2><span class="star">✦</span> 先看這裡</h2>
<div class="hand"></div>
<div class="grid">
{project_card}
</div>
</section>

<section class="sec">
<h2><span class="star">✦</span> 論文庫</h2>
<div class="hand"></div>
<div class="grid">

{cards}

<div class="card soon">
<div class="big">🐣</div>
<b>更多論文，陸續加入中…</b>
<p>丟一篇 PDF 給 Claude Code，說「導讀這篇」</p>
</div>

</div>
</section>

<section class="sec" id="ask">
<h2><span class="star">✦</span> Ask Me</h2>
<div class="hand"></div>
<div class="askbox">
<span class="soon-badge">Coming soon</span>
<p class="q">想知道某個議題是怎麼發展的？哪些論文彼此引用、互相影響？</p>
<div class="askrow"><input type="text" disabled placeholder="例如：Retrieval 是怎麼一步步走進生成模型的？"><button type="button" disabled>Ask</button></div>
<p class="how">這一區之後會用每篇 memory 的 <code>builds_on</code>／<code>related</code>／<code>concepts</code> 建出跨論文知識圖譜，依時間軸回答「某個關鍵議題的發展歷史」，並列出每一步的原文出處。資料已經開始累積：<a href="data/papers.json">data/papers.json</a>。網頁版完成之前，可以先用本專案的 MCP server，從 Claude 或 Gemini 直接問這些筆記。</p>
<div class="lineage"><span class="lt">目前的傳承關係</span>
{lineage(papers)}
</div>
</div>
</section>

<footer>
<span>© {date.today().year} <b>Paper Memory</b>・論文導讀 × 個人知識圖譜（期末專案 Demo）</span>
<span>Built with Claude Code 🦉・版面風格參考 <a href="https://diveai-lab.github.io/diveai-lessons/">DiveAI 講義庫</a></span>
</footer>

</div>
</body></html>
"""


def main() -> None:
    papers = load_papers()
    (DOCS / "data").mkdir(parents=True, exist_ok=True)
    (DOCS / "data" / "papers.json").write_text(
        json.dumps({"generated": date.today().isoformat(), "papers": papers}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    (DOCS / "index.html").write_text(render(papers), encoding="utf-8")
    (DOCS / ".nojekyll").touch()
    print(f"✓ docs/index.html（{len(papers)} 篇）＋ docs/data/papers.json")


if __name__ == "__main__":
    main()
