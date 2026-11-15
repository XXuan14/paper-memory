"""tools/ 共用小工具：讀 frontmatter、讀 chunks、逐字比對。"""
import json
import re
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
VAULT = ROOT / "vault"
DOCS = ROOT / "docs"
PAPERS = ROOT / "papers"


def read_note(path: Path) -> tuple[dict, str]:
    """回傳 (frontmatter dict, body)。"""
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m:
        return {}, text
    return yaml.safe_load(m.group(1)) or {}, m.group(2)


def unlink(s: str) -> str:
    """'[[transformer-2017]]' → 'transformer-2017'"""
    return re.sub(r"^\[\[|\]\]$", "", str(s)).split("|")[0].strip()


def load_chunks(slug: str) -> dict[str, dict]:
    path = PAPERS / slug / "chunks.jsonl"
    if not path.exists():
        return {}
    return {c["id"]: c for c in map(json.loads, path.read_text(encoding="utf-8").splitlines()) if c}


def norm(s: str) -> str:
    """逐字比對用：忽略空白、連字號與引號樣式的差異。"""
    s = unicodedata.normalize("NFKC", s)
    s = s.translate(str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'"}))
    return re.sub(r"[\s\-‐‑–—]+", "", s)


def is_verbatim(quote: str, source: str) -> bool:
    """quote（可用 ... 或 … 省略中間）是否逐字出現在 source。"""
    src = norm(source)
    pos = 0
    for part in re.split(r"\s*(?:\.\.\.|…)\s*", quote.strip().strip('"“”')):
        p = norm(part)
        if not p:
            continue
        idx = src.find(p, pos)
        if idx < 0:
            return False
        pos = idx + len(p)
    return True
