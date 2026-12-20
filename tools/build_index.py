#!/usr/bin/env python3
"""從 vault/papers/*.md 的 frontmatter 產生首頁與 Ask Me 資料。

用法：
    python tools/build_index.py

輸出：
    docs/index.html        專案說明 → 論文庫 → 知識圖譜 → Ask Me
    docs/data/papers.json  論文 metadata、五問的每條主張與引文、概念定義（圖譜、Ask Me、AI 聊天共用）
    docs/.nojekyll
不要手改輸出檔；要改版面請改這支程式或 docs/assets/home.css。
"""
import json
import re
from datetime import date
from html import escape

from check import MUST_CITE, QUOTE_RE, REF_RE, section_bodies
from common import DOCS, VAULT, read_note, unlink
from graph import graph_svg
from sources import clip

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
    by = {p["slug"]: p for p in papers}

    def depth(slug: str, seen: tuple = ()) -> int:
        """builds_on 鏈的長度：同一年的論文，被繼承的排前面。"""
        ups = [b for b in by[slug]["builds_on"] if b in by and b not in seen]
        return 1 + max((depth(b, (*seen, slug)) for b in ups), default=-1)

    return sorted(papers, key=lambda p: (p["year"] or 0, depth(p["slug"]), p["slug"]))


def plain(md: str) -> str:
    """去掉 Markdown 記號與引用標記，留下純文字。"""
    md = REF_RE.sub("", md)
    md = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", r"\1", md)
    md = re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", md).replace("**", "")
    return re.sub(r"(?<=[，。；：、）」])\s+", "", re.sub(r"\s+", " ", md)).strip()


def load_claims(slug: str) -> dict:
    """五問的每一條主張（附引用 id），以及這些 id 的逐字引文。"""
    _, body = read_note(VAULT / "papers" / f"{slug}.md")
    secs = section_bodies(body)
    claims = []
    for head in MUST_CITE:
        for line in filter(str.strip, secs.get(head, "").splitlines()):
            claims.append({"section": head.split(" ", 2)[2], "text": plain(line),
                           "cites": list(dict.fromkeys(REF_RE.findall(line)))})
    used = {c for claim in claims for c in claim["cites"]}
    quotes = {cid: {"page": int(cid[1:].split("-")[0]), "text": clip(text)}
              for text, cid in QUOTE_RE.findall(body) if cid in used}
    return {"claims": claims, "quotes": quotes}


def load_concepts(papers: list[dict]) -> list[dict]:
    """概念的定義，以及它在每篇論文裡扮演的角色。"""
    slugs = {p["slug"] for p in papers}
    concepts = []
    for path in sorted((VAULT / "concepts").glob("*.md")):
        _, body = read_note(path)
        definition = re.search(r"^> (.+)$", body, re.M)
        roles = re.findall(r"^- \[\[([^\]]+)\]\]\s*(?:—\s*(.*))?$", body, re.M)
        concepts.append({"name": path.stem, "definition": definition.group(1) if definition else "",
                         "papers": [{"slug": s, "role": role} for s, role in roles if s in slugs]})
    return concepts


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


def render(papers: list[dict], concepts: list[dict]) -> str:
    n_edges = sum(len(p["builds_on"]) for p in papers)
    project = DOCS / "project" / "index.html"
    project_card = f"""<a class="card wide" href="project/">
<span class="tape"></span>
<span class="no">期末專案・說明</span>
<h3>論文導讀 × 個人知識圖譜 Workflow</h3>
<p>這個網站是怎麼來的？用概念圖說明三個模組：陌生論文導讀（學習／直接輔助、附原文出處）→ Obsidian 個人知識庫 → 跨論文知識脈絡（Ask Me）。以及背後的 harness：CLAUDE.md、Skills、Python 小工具。丟進 inbox/ 就能開始導讀。</p>
<div class="tags"><span class="tag">{slide_count(project)} 頁簡報</span><span class="tag">概念圖</span><span class="tag">← → 翻頁</span></div>
<span class="go">看專案說明 →</span>
</a>""" if project.exists() else ""
    cards = "\n\n".join(paper_card(p) for p in papers)

    return f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Paper Memory 論文記憶庫</title>
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; style-src 'self' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; connect-src 'self' https://api.anthropic.com">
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

<section class="sec" id="graph">
<h2><span class="star">✦</span> 知識圖譜</h2>
<div class="hand"></div>
<div class="graphbox">
<div class="graph">
{graph_svg(papers, concepts)}
</div>
<p class="legend"><span class="key paper">論文</span><span class="key concept">概念</span><span>粗箭頭＝後面的論文建立在前面的論文之上。點任何一個節點看說明。</span></p>
<div class="ginfo" id="ginfo" aria-live="polite"></div>
</div>
</section>

<section class="sec" id="ask">
<h2><span class="star">✦</span> Ask Me</h2>
<div class="hand"></div>
<div class="askbox">
<p class="q">想知道某個議題是怎麼發展的？哪些論文彼此影響？</p>
<div class="tabs" role="tablist">
<button type="button" role="tab" id="tab-search" aria-controls="pane-search" aria-selected="true">📚 查筆記</button>
<button type="button" role="tab" id="tab-chat" aria-controls="pane-chat" aria-selected="false">💬 AI 聊天（自備 key）</button>
</div>

<div id="pane-search" role="tabpanel" aria-labelledby="tab-search">
<form class="askrow" id="ask-form"><input type="text" id="ask-input" aria-label="問題" placeholder="例如：Retrieval 是怎麼走進生成模型的？" autocomplete="off"><button type="submit">Ask</button></form>
<div class="sugs" id="ask-sugs"><button type="button">Retrieval 是怎麼走進生成模型的？</button><button type="button">Self-Attention</button><button type="button">負樣本怎麼選？</button><button type="button">生女兒對媽媽收入的影響</button></div>
<div id="ask-out" aria-live="polite"></div>
<p class="how">用關鍵字比對我的筆記，再沿 <code>builds_on</code> 排成時間軸。不經過 AI，所以只會找到筆記裡寫過的內容。</p>
</div>

<div id="pane-chat" role="tabpanel" aria-labelledby="tab-chat" hidden>
<div class="keybox">
<label for="chat-key">Claude API key</label>
<div class="askrow"><input type="password" id="chat-key" placeholder="sk-ant-…" autocomplete="off" spellcheck="false"><button type="button" id="key-clear">清除</button></div>
<p class="how">key 只存在這個分頁，關掉分頁就消失；它會從你的瀏覽器直接送到 <code>api.anthropic.com</code>，本站沒有伺服器，收不到它。費用算在你的帳號，建議使用設了額度上限的 key。</p>
</div>
<div class="chatlog" id="chat-log" aria-live="polite"></div>
<form class="askrow" id="chat-form"><input type="text" id="chat-input" aria-label="訊息" placeholder="例如：DPR 和 RAG 的檢索器差在哪裡？" autocomplete="off"><button type="submit" id="chat-send">送出</button></form>
<p class="how">AI 會讀這個網站上的筆記再回答，並標出 📄 原文出處；找不到對應引文的出處會標成 ⚠️。回答仍可能有錯，重要的地方請點出處確認。</p>
</div>
</div>
</section>

<footer>
<span>© {date.today().year} <b>Paper Memory</b>・論文導讀 × 個人知識圖譜（期末專案 Demo）</span>
<span>Built with Claude Code 🦉・版面風格參考 <a href="https://diveai-lab.github.io/diveai-lessons/">DiveAI 講義庫</a></span>
</footer>

</div>
<script type="module" src="assets/ask.js"></script>
</body></html>
"""


def main() -> None:
    papers = load_papers()
    concepts = load_concepts(papers)
    (DOCS / "data").mkdir(parents=True, exist_ok=True)
    (DOCS / "data" / "papers.json").write_text(
        json.dumps({"generated": date.today().isoformat(),
                    "papers": [{**p, **load_claims(p["slug"])} for p in papers],
                    "concepts": concepts}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    (DOCS / "index.html").write_text(render(papers, concepts), encoding="utf-8")
    (DOCS / ".nojekyll").touch()
    print(f"✓ docs/index.html（{len(papers)} 篇）＋ docs/data/papers.json")


if __name__ == "__main__":
    main()
