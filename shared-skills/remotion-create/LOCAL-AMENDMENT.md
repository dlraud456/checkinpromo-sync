# LOCAL AMENDMENT — remotion-create (2026-11-26)

Source: https://github.com/remotion-dev/skills/tree/main/skills/remotion-create (fetched 2026-11-26; companion files `video-layout.md`, `tailwind.md`, `agents/`, `assets/` were not copied — see the repo for those).

## Precedence (absolute)

Our `뮤즈 롱폼 제작 표준 가이드 v7.1` (`~/workspace/tax-etf-video/youtube_workflow.md`) always wins. Where this skill conflicts with v7.1, follow v7.1. In particular:

- Design tone stays **dark navy + Corporate motion (200–400ms)**, not the skill's generic defaults.
- Rendering stays **`--concurrency=1`**, 8 scenes rendered separately, merged with ffmpeg + ambient BGM. Never change the render pipeline because the skill suggests otherwise.
- All animation stays **frame-driven** (`useCurrentFrame`, `interpolate`, `spring()`). No wall-clock/rAF animation (see workflow v7 §7.3–7.4).
- Voice stays **Aoede (1st priority)**, Gemini TTS scene-batched synthesis. This skill says nothing about TTS — do not import any voice choice from it.
- Thumbnails follow v7.1 §5 (1280×720, left text + right comparison card, bottom-right duration-badge area empty), not any layout from this skill.

## What to take from this skill

- Scaffold command for a genuinely new project: `npx create-video@latest --yes --blank --no-tailwind`. (Our episode projects already exist — use only for new ones.)
- Open Remotion Studio preview before editing a composition, keep it running while working.
- Multi-scene videos: give every independently editable clip its own authored JSX node; follow the multi-scene guidance for scene composition structure.
- Video-first layout and text-sizing guidance from `video-layout.md` (repo) when sizing on-canvas text.
