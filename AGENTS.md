# AGENTS.md

本專案的完整規格寫在 **`CLAUDE.md`**，請先讀它並完全遵守。Codex 與 Claude Code 共用同一份規格。

三個工作流程和一份網頁視覺規格寫成 skill，放在 `.claude/skills/` 底下。若 harness 不會自動載入 skill，請手動閱讀並照步驟執行：

- `.claude/skills/paper-inbox/SKILL.md`：使用者說「處理 inbox」時使用。逐篇處理 `inbox/` 裡的 PDF，完成後歸檔到 `papers/`。
- `.claude/skills/paper-reading/SKILL.md`：收到論文 PDF 時使用。內容包含五個導讀重點、學習／直接輔助兩種模式，以及如何寫 memory。
- `.claude/skills/paper-page/SKILL.md`：寫好 memory 之後使用，把 memory 轉成導讀簡報網頁。
- `.claude/skills/paper-memory2-web/SKILL.md`：網頁視覺規格（元件 class、色票、版面限制、SVG 畫法）。寫或修改 `docs/` 底下任何翻頁簡報時都要照它。

完成的標準：`python tools/check.py <slug>` 回報 0 error。
