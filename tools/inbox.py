#!/usr/bin/env python3
"""inbox/：丟論文 PDF 的入口。

用法：
    python tools/inbox.py list
        列出待處理的 PDF，附上頁數和第一頁開頭（幫助取 slug），並標出已經歸檔過的重複檔案。
    python tools/inbox.py archive inbox/<file>.pdf --slug <slug>
        處理完成後歸檔：先跑 check.py，0 error 才把 PDF 從 inbox/ 移到 papers/<slug>/paper.pdf。

安全規則：
- 只會移動 inbox/ 裡的檔案；check 沒過就不動，PDF 留在 inbox/。
- papers/<slug>/paper.pdf 已存在且內容不同時拒絕覆蓋；內容相同（重複丟入）時只移除 inbox 裡的副本。
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import fitz  # PyMuPDF

from common import PAPERS, ROOT

INBOX = ROOT / "inbox"
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*-\d{4}$")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def archived_hashes() -> dict[str, str]:
    return {sha(p): p.parent.name for p in PAPERS.glob("*/paper.pdf")}


def cmd_list() -> None:
    pdfs = sorted(p for p in INBOX.iterdir() if p.is_file() and p.suffix.lower() == ".pdf") if INBOX.exists() else []
    if not pdfs:
        print("inbox 是空的。把論文 PDF 丟進 inbox/，再跟 Claude Code 說「處理 inbox」。")
        return
    known = archived_hashes()
    print(f"inbox 共 {len(pdfs)} 篇待處理：\n")
    for p in pdfs:
        dup = known.get(sha(p))
        doc = fitz.open(p)
        title = (doc.metadata or {}).get("title") or ""
        first = re.sub(r"\s+", " ", doc[0].get_text()).strip()[:240] if doc.page_count else ""
        print(f"■ inbox/{p.name}（{doc.page_count} 頁）" + (f"  ⚠ 與已歸檔的 {dup} 相同" if dup else ""))
        if title:
            print(f"  PDF metadata title：{title}")
        print(f"  第一頁開頭：{first} …")
        print()


def cmd_archive(pdf: str, slug: str) -> None:
    src = Path(pdf).resolve()
    if src.parent != INBOX.resolve():
        raise SystemExit(f"✗ 只能歸檔 inbox/ 裡的檔案：{pdf}")
    if not src.exists():
        raise SystemExit(f"✗ 找不到 {pdf}")
    if not SLUG_RE.match(slug):
        raise SystemExit(f"✗ slug 格式要是 <短名>-<年份>（小寫、連字號），例如 rag-2020；收到 {slug!r}")

    print(f"→ 先驗證 {slug} 是否完成（check.py）")
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "check.py"), slug], cwd=ROOT)
    if r.returncode != 0:
        raise SystemExit(f"✗ check.py 還有 error，PDF 留在 inbox/{src.name}。修好後再歸檔。")

    dest = PAPERS / slug / "paper.pdf"
    if dest.exists():
        if sha(dest) != sha(src):
            raise SystemExit(f"✗ {dest.relative_to(ROOT)} 已存在而且內容不同，拒絕覆蓋。請換一個 slug 或手動處理。")
        src.unlink()
        print(f"✓ papers/{slug}/paper.pdf 已是同一份檔案，移除 inbox/{src.name} 的重複副本")
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dest))
        print(f"✓ inbox/{src.name} → papers/{slug}/paper.pdf")

    meta_path = PAPERS / slug / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {"slug": slug}
    meta["source"] = {"inbox_file": src.name, "archived": date.today().isoformat()}
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    a = sub.add_parser("archive")
    a.add_argument("pdf")
    a.add_argument("--slug", required=True)
    args = ap.parse_args()
    if args.cmd == "list":
        cmd_list()
    else:
        cmd_archive(args.pdf, args.slug)


if __name__ == "__main__":
    main()
