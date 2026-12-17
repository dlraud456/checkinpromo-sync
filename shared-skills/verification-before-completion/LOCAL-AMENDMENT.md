# LOCAL AMENDMENT — verification-before-completion (2026-11-26)

Source: https://github.com/obra/superpowers/tree/main/skills/verification-before-completion (fetched 2026-11-26).

## Precedence

Our `뮤즈 롱폼 제작 표준 가이드 v7.1` (`~/workspace/tax-etf-video/youtube_workflow.md`) always wins. This skill adds a verification habit on top of it; it changes no v7.1 rule (voice, tone, TTS batching, licensing, title/thumbnail rules, ffprobe sync).

## How it applies to our video production

Before telling the user an episode is done (MP4 · SRT · thumbnail · upload pack), verify the actual files with fresh commands — never trust a subagent's "completed" report alone:

- MP4 exists: `ffprobe` the file, confirm duration matches the measured chapters and the file is 1280×720.
- SRT exists: count cues, check first/last timestamps against the measured audio, confirm readable text (no TTS phonetic spellings left in).
- Thumbnail exists: confirm 1280×720 and the v7.1 split layout (left text + right comparison card, bottom-right duration-badge area empty).
- Upload pack exists: confirm the user-confirmed title, measured chapter times, slim description (~500 chars), and the disclaimer/AI notice at the very bottom only.
- Numbers: intro number = slide 1 number = table number (100% match) — re-check, don't assume.
- If any check fails, report the actual state with the evidence (which file, what the command showed). Never say "완료했어요" on the basis of an agent report or a previous run.

## What NOT to import

- The skill is written for software commits/PRs (tests, linter, VCS diff). Translate its gate to our deliverables as above; do not introduce git commits, PRs, or test suites into the video workflow.
