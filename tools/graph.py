"""把論文 ↔ 概念畫成首頁的知識圖譜（SVG）。build_index.py 會呼叫，不用單獨執行。

論文依時間由左到右排，概念由彈簧力拉到相關論文旁邊，最後把重疊的框推開。
沒有用亂數，同樣的 vault 每次都畫出同一張圖。
"""
import math
import re
from html import escape

W, H, PAD = 1000, 560, 14
LINE = 17           # 行高
GAP = 12            # 框與框之間至少留多少


def text_width(s: str) -> float:
    return sum(14 if ord(c) > 0x2E80 else 8 for c in s)


def wrap(label: str, limit: int = 17) -> list[str]:
    """太長的標籤依空白折行。"""
    lines, cur = [], ""
    for word in label.split():
        if cur and len(cur) + 1 + len(word) > limit:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur]


def make_nodes(papers: list[dict], concepts: list[dict]) -> dict[str, dict]:
    nodes = {}
    for i, p in enumerate(papers):
        lines = wrap(p["short"], 12) + [str(p["year"])]
        nodes[p["slug"]] = {
            "kind": "paper", "lines": lines, "links": [],
            "w": max(map(text_width, lines)) * 1.15 + 30, "h": len(lines) * LINE + 20,
            "x": 90 + i * (W - 180) / max(len(papers) - 1, 1), "y": H / 2 + (-70 if i % 2 else 70)}
    for c in concepts:
        links = [p["slug"] for p in c["papers"] if p["slug"] in nodes]
        if not links:
            continue
        lines = wrap(c["name"])
        nodes[f"c:{c['name']}"] = {
            "kind": "concept", "lines": lines, "links": links,
            "w": max(map(text_width, lines)) + 24, "h": len(lines) * LINE + 12}
    # 概念的起點：在相關論文的中心附近，依序繞一圈
    turn = 0
    for n in nodes.values():
        if n["kind"] == "concept":
            around = [nodes[s] for s in n["links"]]
            angle = turn * 2.4          # 黃金角，避免疊在一起
            n["x"] = sum(a["x"] for a in around) / len(around) + 120 * math.cos(angle)
            n["y"] = sum(a["y"] for a in around) / len(around) + 150 * math.sin(angle)
            turn += 1
    return nodes


def clamp(n: dict) -> None:
    n["x"] = min(max(n["x"], PAD + n["w"] / 2), W - PAD - n["w"] / 2)
    n["y"] = min(max(n["y"], PAD + n["h"] / 2), H - PAD - n["h"] / 2)


def separate(items: list[dict]) -> bool:
    """把重疊的框沿重疊較少的方向推開；論文只上下移動，維持時間順序。回傳是否還有重疊。"""
    moved = False
    for i, a in enumerate(items):
        for b in items[i + 1:]:
            ox = (a["w"] + b["w"]) / 2 + GAP - abs(a["x"] - b["x"])
            oy = (a["h"] + b["h"]) / 2 + GAP - abs(a["y"] - b["y"])
            if ox <= 0 or oy <= 0:
                continue
            moved = True
            axis, push = ("x", ox) if ox < oy and "paper" not in (a["kind"], b["kind"]) else ("y", oy)
            sign = 1 if a[axis] >= b[axis] else -1
            a[axis] += sign * push / 2
            b[axis] -= sign * push / 2
            clamp(a)
            clamp(b)
    return moved


def layout(nodes: dict[str, dict]) -> None:
    items = list(nodes.values())
    for _ in range(300):
        for n in items:
            if n["kind"] != "concept":
                continue
            fx = fy = 0.0
            for s in n["links"]:                       # 彈簧：離論文約 130
                dx, dy = nodes[s]["x"] - n["x"], nodes[s]["y"] - n["y"]
                d = math.hypot(dx, dy) or 1
                fx += dx / d * (d - 130) * 0.05
                fy += dy / d * (d - 130) * 0.05
            for m in items:                            # 斥力
                if m is not n:
                    dx, dy = n["x"] - m["x"], n["y"] - m["y"]
                    d2 = max(dx * dx + dy * dy, 100)
                    fx += dx / d2 * 130
                    fy += dy / d2 * 130
            n["x"] += fx
            n["y"] += fy
            clamp(n)
    for _ in range(400):
        if not separate(items):
            break


def border_point(a: dict, b: dict) -> tuple[float, float]:
    """從 a 中心往 b 走，碰到 b 外框（多留 4）的點：箭頭停在這裡。"""
    dx, dy = a["x"] - b["x"], a["y"] - b["y"]
    k = min((b["w"] / 2 + 4) / abs(dx) if dx else math.inf, (b["h"] / 2 + 4) / abs(dy) if dy else math.inf)
    return b["x"] + dx * k, b["y"] + dy * k


def graph_svg(papers: list[dict], concepts: list[dict]) -> str:
    nodes = make_nodes(papers, concepts)
    layout(nodes)
    out = [f'<svg viewBox="0 0 {W} {H}" role="group" aria-label="論文與概念的知識圖譜">',
           '<defs><marker id="ah-graph" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" '
           'orient="auto"><path d="M0,0 L10,5 L0,10 z"/></marker></defs>']
    for nid, n in nodes.items():
        for s in n["links"]:
            a = nodes[s]
            out.append(f'<line class="ge" data-a="{escape(s)}" data-b="{escape(nid)}" '
                       f'x1="{a["x"]:.0f}" y1="{a["y"]:.0f}" x2="{n["x"]:.0f}" y2="{n["y"]:.0f}"/>')
    for p in papers:
        for s in p["builds_on"]:
            if s in nodes:
                a, b = nodes[s], nodes[p["slug"]]
                x, y = border_point(a, b)
                out.append(f'<line class="ge lineage-edge" data-a="{escape(s)}" data-b="{escape(p["slug"])}" '
                           f'x1="{a["x"]:.0f}" y1="{a["y"]:.0f}" x2="{x:.0f}" y2="{y:.0f}" marker-end="url(#ah-graph)"/>')
    for nid, n in nodes.items():
        top = n["y"] - (len(n["lines"]) - 1) * LINE / 2 + 5
        label = escape(re.sub(r"\s+", " ", " ".join(n["lines"])))
        texts = "".join(f'<text x="{n["x"]:.0f}" y="{top + i * LINE:.0f}">{escape(t)}</text>'
                        for i, t in enumerate(n["lines"]))
        out.append(f'<g class="gn {n["kind"]}" data-id="{escape(nid)}" tabindex="0" role="button" aria-label="{label}">'
                   f'<rect x="{n["x"] - n["w"] / 2:.0f}" y="{n["y"] - n["h"] / 2:.0f}" '
                   f'width="{n["w"]:.0f}" height="{n["h"]:.0f}" rx="{14 if n["kind"] == "paper" else 13}"/>{texts}</g>')
    return "\n".join(out) + "\n</svg>"
