---
name: paper-page
description: 把一篇論文的 memory（vault/papers/<slug>.md）轉成手帳風的導讀翻頁簡報（docs/papers/<slug>/index.html），並更新首頁。在 paper-reading 完成後使用，或在使用者說「產生／更新某篇論文的導讀網頁」時使用。
---

# paper-page：memory → 導讀簡報

開始前先讀兩份規格：

- `CLAUDE.md` §5：頁面**結構**，也就是骨架、slide 順序、每張對應 memory 的哪一節。
- skill **`paper-memory2-web`**：頁面**視覺**，包括元件 class、色票、版面限制、SVG 畫法。版面元件只能用它 §4 列出的 class。

## 步驟

1. **讀來源**
   - 讀 `vault/papers/<slug>.md`。
   - 參考現有的 `docs/papers/*/index.html`，保持風格一致。
2. **規劃引用**：從 memory 挑出每張 slide 要用的主張和 chunk id。主張盡量沿用 memory 已經引用過的 id，因為那些引文都已經驗證過。
3. **照 §5.2 的順序寫 11 張 slide**
   - 濃縮，不要照搬：簡報上的每段字都要比 memory 更短。
   - `method` 頁畫一張 inline SVG 方法圖，畫法照 `paper-memory2-web` §5。「這篇的新元件」（黃底）指的是本篇論文提出的部分。
   - `story` 頁固定五格：問題 → 缺口 → 方法 → 證據 → 結論，每格 ≤ 30 字，並附 cite。
   - `dialogue` 頁從 memory 的討論紀錄挑 3–6 則代表性訊息，第一則標出模式。
   - `links` 頁：
     - 相關論文用 `<a class="plink" href="../<slug>/">`。
     - 還沒有網頁的論文改用 `<span class="plink off">`。
4. **填 sources**：執行 `python tools/sources.py <slug>`，它會掃描頁面上所有的 cite／qt id，自動寫入 `<script id="sources">`。不要手寫這一段。
5. **重建首頁**：`python tools/build_index.py`
6. **驗證**：`python tools/check.py <slug>`
   - 有 error 就修到 0。
   - warning（例如字數過多）盡量處理。
7. **目視檢查**（可以的話）：`python -m http.server -d docs 8000`，逐頁看有沒有文字溢出。最後再過一次 `paper-memory2-web` §8 的自我檢查。

## 常見錯誤

- 引用 chip 的 `data-ref` 打錯，或沒放進 sources → check.py 會抓到。
- quotes 頁的 `.qt` 引文多了或少了字：直接從 memory 或 `retrieve.py --id` 的輸出複製，不要憑記憶打。節錄時省略處用 ` ... `。
- 寫了 inline `style=`：改用 `paper-memory2-web` §4 的 class。真的需要新元件時，照它 §7 加到 `deck.css`，並更新那張元件表。
- 忘了在第一張 slide 加 `active`。
