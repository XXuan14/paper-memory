# AGENTS.md

本專案的完整規格寫在 **`CLAUDE.md`**，請先讀它並完全遵守。Codex 與 Claude Code 共用同一份規格。

兩個工作流程寫成 skill，放在 `.claude/skills/` 底下。若 harness 不會自動載入 skill，請手動閱讀並照步驟執行：

- `.claude/skills/paper-reading/SKILL.md`：收到論文 PDF 時使用。內容包含五個導讀重點、學習／直接輔助兩種模式，以及如何寫 memory。
- `.claude/skills/paper-page/SKILL.md`：寫好 memory 之後使用，把 memory 轉成導讀簡報網頁。

完成的標準：`python tools/check.py <slug>` 回報 0 error。
