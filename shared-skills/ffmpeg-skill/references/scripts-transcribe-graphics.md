# Script reference — Transcribe, graphics and review

caption.py --transcribe/ASR engine routing, the MCP server, graphics.py templates, brand.json, report.py, multicam.py, verify.py and look.py. Open for transcription, motion graphics, branding or visual review. `--help` on the script lists every flag.

### caption.py --transcribe — optional local speech-to-text

For Vietnamese, run `doctor --json` and inspect `fonts.scripts.vi`. Use an installed
multilingual Whisper model, for example
`caption.py input.mp4 --transcribe --lang vi --engine faster-whisper --model base`.
To use reviewed captions, pass `--srt vi.srt --lang vi`; keep the SRT in UTF-8.
If automatic lookup cannot verify the font, inspect the burned accents or point
`--fonts-dir` and `--font` at a known face such as Noto Sans or DejaVu Sans.
The burn-in tests use supplied cues and leave speech-recognition accuracy for review.
If `parakeet-mlx`, `parakeet-cli` (parakeet.cpp, with a `.gguf`), `whisper-cli` (whisper.cpp),
`faster-whisper` or `whisper` is installed,
`caption.py input.mp4 --transcribe [--language ja] [--model base] [--engine auto]` writes the
SRT from the audio and burns it (combine with `--animate pop --karaoke`). `--engine auto` (default,
or `FFMPEG_SKILL_ASR_ENGINE`) runs Parakeet for English speech -- an English `--language`, else
English from whisper.cpp's language detector -- and Whisper for any other language. When neither
can name the language, a Whisper engine that can run goes first. When none can (none installed, or
every one failed), an English-only Parakeet model is not run on speech nobody named: the call is
refused before anything is written (`reason: english_only`), so pass `--language`
(`--filler-lang` for `silence.py`), `en` included, or install a Whisper engine for other languages.
`--engine parakeet-mlx|parakeet.cpp|whisper.cpp|faster-whisper|openai-whisper` forces one (a
missing one is `kind: missing_tool`; an installed one that fails is `kind: input`, `reason:
engine_failed`, with its own error line in `detail`). Without a language whisper.cpp is passed
`-l auto` (its own default is English), else the named or detected language, and `-mc 0` (no
previous-text context, so one hallucinated line is not repeated to the end of the file; #318). `--model` is the
whisper model (default `FFMPEG_SKILL_ASR_MODEL`, this machine's default, else `base`); a Parakeet engine takes it only when it names a Parakeet model
(`mlx-community/parakeet-*` or a `.gguf`), else `PARAKEET_MODEL` / `PARAKEET_CPP_MODEL`, else the
English `tdt-0.6b-v2`. A Parakeet model in `FFMPEG_SKILL_ASR_MODEL` goes to the Parakeet engines
only (the Whisper engines keep `base`); one given with `--model` goes to whichever engine runs.
A non-English `--language` on an English-only Parakeet model is refused; a
multilingual (v3) model assumes no language, so it runs when the language is not known. The result's
`transcription` names the engine, model and routing. `silence.py --transcribe` (with `--filler`
or a sentence flag) takes the same `--engine` and `--model`.
Nothing is required: without an engine it prints install hints and the user can supply `--text`
cues instead. When engines are installed but none transcribed, the refusal names each and why
instead (`reason: engine_failed`, or `english_only` for a Parakeet engine auto passed over for
another language). The skill's own code downloads nothing, and every engine transcribes on this
machine -- the audio is never uploaded. An engine may fetch its *model weights* the
first time it runs: parakeet-mlx downloads `mlx-community/parakeet-tdt-0.6b-v2` (or the `--model` /
`PARAKEET_MODEL` repo) from Hugging Face into its cache; faster-whisper (also from Hugging Face)
and openai-whisper (from OpenAI) fetch theirs on first use too. faster-whisper is a library that
runs inside the skill's own process, so its download is made from that process.
`HF_HUB_OFFLINE=1` keeps the Hugging Face ones on the cached copy afterwards. parakeet.cpp and
whisper.cpp only read a model file you downloaded. Always tell the user which engine was used,
and treat the transcript as a draft to review.

### MCP server — the toolkit for any MCP client
`python3 mcp/server.py` speaks MCP over stdio; each script is a tool taking
named args (flags without dashes, underscores for hyphens) or `argv`. Config
for Claude Desktop / Claude Code:
`{"mcpServers": {"ffmpeg-skill": {"command": "python3", "args": ["~/.claude/skills/ffmpeg-skill/mcp/server.py"]}}}`.
Inside this skill, call the scripts directly; the server is for other hosts.

### graphics.py — motion-graphics templates
```
graphics.py INPUT --template lower-third|title|chapter|progress|countdown|bug|sticker|hook|meme
            [--name] [--title] [--subtitle] [--text] [--top] [--bottom] [--duration 3]
            [--from N] [--start S] [--end E] [--position CORNER] [--margin PX] [--platform NAME]
            [--brand brand.json] [--primary RRGGBB] [--scale 1.0] [--lang XX]
            [--wrap phrase|measured] [--text-render auto|ass|drawtext] [--write-ass OUT.ass]
            [--emoji auto|color|png|mono|none] [--emoji-assets DIR] [--emoji-scale 1.0] [--emoji-max 60] [-o OUT]
            [--keep-alpha [--alpha-codec prores4444|qtrle|png|vp9] [--alpha-mode straight|premultiplied] | --drop-alpha]
```

`placement` is the union of the template's box over four instants of its own span, measured on the written size (#547); `touches_edge` says which frame edges it reaches (a bar that is full width by design reaches them too).
`--keep-alpha` draws the template on the input's alpha (a canvas from `background.py --transparent`,
or any alpha clip) and writes it in an alpha line (see `background.py`; ProRes 4444 by default) with
the source's colour tags kept (an RGB input that is neither HDR nor BT.2020, on a ProRes 4444/VP9 line: BT.709 YUV, tagged BT.709): boxes and bars are composited as layers with their alpha, drawtext and
libass (`alpha=1`) draw into the alpha, all at 4:4:4. The `alpha` step checks that the written
stream stores an alpha plane, that no frame's alpha fell below the source's, and that the output
did not go opaque in every frame the source was transparent in. Without `--keep-alpha` on a source
whose alpha is used, the output is opaque and the `alpha` step fails (`alpha_dropped`);
`--drop-alpha` says an opaque output is wanted. `--codec` with `--keep-alpha` is refused.

Since 1.16 a label too wide for the frame is broken into lines by the same phrase-aware wrap
caption.py uses (`--wrap phrase|measured`; see `references/scripts-caption.md`) instead of running off the edge —
the hook card, the meme lines and the sticker chip. A label that already fits is untouched.

Drawn with drawbox/drawtext/overlay — no PNG assets needed. Sizes scale with
the frame's short side; colours, font and safe margin come from `--brand`.
Lower-third slides in over 0.4 s and out over 0.3 s; title/chapter/bug/sticker fade in and out
over 0.3 s. A `--start`/`--end` window shorter than the two together shares itself between
them (the fades half each, the slide 4:3), so the graphic still leaves faded out or off the frame.
Non-Latin `--name`/`--title`/`--subtitle` text picks a font file by script the
same way `caption.py` does (`--lang XX` disambiguates Han-only text; no font for
the script fails the job). Arabic and Hebrew are already correct through drawtext
on a build with `--enable-libfribidi` (bidi + joining). What drawtext cannot do on
any build is reorder and re-cluster — Devanagari matras, Thai/Lao mark stacking —
because it does not use harfbuzz. Since 1.15 `--text-render auto` (the default)
therefore routes those scripts through libass: the template's geometry is written
as a generated `<output>_gfx.ass` (`--write-ass PATH` names it) and burned with
`ass=`, reported as `text_renderer: "ass"` with `script` and `ass` in the JSON.
Latin/CJK/Arabic frames are pixel-identical to 1.14 (the drawtext command
line is not: since 1.15 every drawn label is passed as `textfile=<tmp>:expansion=none`
rather than `text=`, so a `--dry-run` compared against 1.14 differs by design). `--text-render ass` forces the
route; `--text-render drawtext` with a shaping script is refused by name rather
than rendering a wrong frame. See `references/gotchas.md#fonts-by-script`.
`--emoji*` works as on `caption.py` (`references/scripts-caption.md`); a template whose text is *only* emoji
and that this machine can draw none of is `kind: input`, because that frame would
be blank. `--emoji none` strips the clusters from the drawn text, and a job whose
emoji would fall to `mode: mono` is routed through libass (which has a font
fallback chain) instead of drawtext (which does not, and would draw an empty box).
A label that is drawn on more than one line (given with newlines, or wrapped to the
frame) goes through libass the same way on FFmpeg 8.0, 8.0.1 and 8.1.0, whose drawtext
draws the font's missing-glyph box at the end of every line but the last (fixed in
8.0.2 and 8.1.1); `--text-render drawtext` keeps drawtext there and warns.

Every drawn label goes to drawtext as `textfile=<path>:expansion=none`. The file
is UTF-8, mode 0600, in a private per-run temp directory created with
`tempfile.mkdtemp()`, written only when the command that names it actually runs
(so `--dry-run` and the ASS route write nothing) and removed when the process
ends. A plan printed by `--dry-run` therefore names a path that does not exist.

The social templates below are usable from a `render.py` project too: a `graphics[]` entry takes `text`, `top`,
`bottom`, `duration`, `margin` and `platform` alongside the older keys.
1.14 adds three social templates: `sticker` (`--text`, a filled chip that pops in at
`--position`), `hook` (`--title --duration 3`, the full-width opening card with a thin progress
bar along the top that empties as the card's time runs out) and `meme` (`--top` / `--bottom`,
upper-case white with a heavy black outline). `--platform NAME` takes each edge's margin from
that destination's safe zone (see "Delivery templates" in `references/scripts-templates-scenes.md`), so a sticker stays off TikTok's
like column; `--margin PX` sets all four edges and wins over `--platform`.

### brand.json — one file for fonts, colours, logo, margins
```json
{"font": "Noto Sans CJK JP", "font_file": "fonts/NotoSansCJK-Bold.ttc",
 "colors": {"primary": "FF6A00", "text": "FFFFFF", "outline": "000000", "background": "0B1D2A"},
 "logo": "logo.png", "logo_position": "top-right", "logo_scale": 160, "logo_opacity": 0.9,
 "safe_margin": 48, "lang": "ja",
 "styles": {"caption": {"font": "Noto Sans CJK JP", "size": 28, "colour": "FFFFFF", "box": false, "position": "bottom"}},
 "caption": {"size": 28, "position": "bottom", "animate": "pop", "karaoke": true, "bold": true}}
```
`caption.py --brand`, `overlay.py --brand --logo`, `graphics.py --brand`, and
`"brand": "brand.json"` in a render project. Explicit flags still win.
`styles.caption` (1.12) is the one caption look every project shares —
`{font, size, colour, box, position}`, British or American spelling of colour —
read by `caption.py` and, for `font` and `colour`, by `graphics.py`; it wins
over the older top-level `caption` block where both set the same key, and that
block still carries the burn-in-only defaults (`animate`, `karaoke`, `bold`,
`outline`). `"lang"` is the script hint `--lang` would give. A key no tool
reads is refused, naming it (`loudness`, read by none, gets a note), and a
`font_file` that is not a font is refused where text is drawn with it. When a
user mentions brand guidelines, colours, "our font" or a logo, ask for or
write a brand.json once and reuse it across every output.

### report.py — HTML delivery report
```
report.py --after FINAL [--before SOURCE] [--platform youtube] [--commands cmds.txt] [--notes notes.md] [--title T] [--no-sheets] [-o report.html]
```
One self-contained HTML: before/after facts and contact sheets, loudness,
compliance table with fixes, commands. Produce it for any multi-step job and
hand the path to the user together with the numbers. Each section it builds is a
`verification` step (`loudness` per file with audio, `compliance` for
`--platform` with `passed` saying what the table found, `contact_sheet` per
file); a section that could not be built is `ok: false` with the child's
`reason` and `message` and a `report_section_missing` warning, so the report is
`verified: false` rather than silently shorter.

### multicam.py — align several cameras and switch between them
```
multicam.py REF CAM2 [CAM3 ...] [--switch "START-END:CAM,..."|energy [--min-shot 1.5]] | [--auto N]
            [--audio IDX] [--fix-drift] [--edl cuts.txt]
            [--offsets-only] [--width W --height H --fps N] [-o OUT]
```
All inputs are aligned to the first one by audio (same engine as `sync.py`,
`--fix-drift` for long takes). `--switch` names which camera is on screen for
each range of the reference timeline (gaps fall back to camera 0; ranges that overlap are
refused, `kind: input`, since each moment has one camera), `--auto N`
simply alternates every N seconds. Under `--fix-drift` a drifting camera's picture is retimed
with its sound (`setpts=(PTS-STARTPTS)/ratio`), so a range lasts its reference length on both;
`--write-project`'s clips name that camera's own in/out, with the ratio as the clip's `speed`
(render.py plays it at that rate, so it lasts its reference length there too), and the project states
`"transition": {"type": "none"}`: a switch is a cut, and render.py's default 0.5 s crossfade at every join
would run the timeline 0.5 s a switch short and move each later switch. Audio comes from the reference unless
`--audio` picks another input, e.g. an external recorder that has no video.
`--offsets-only` reports offsets and confidence without rendering. `cuts` names
the camera actually rendered: a range whose camera has not started yet plays
camera 0, and a `camera_not_started` entry in `diagnostics.fallbacks` names the
camera that was asked for.

**`--switch energy` (1.18)** auto-switches to whichever camera (of those with
a video stream) measures the loudest audio at each 0.25 s window on the
reference timeline, then folds any run shorter than `--min-shot` (default
1.5 s) into its neighbour so the cut never lingers on a shot too short to
read. A measured loudest-camera pick, the same spirit as `scenes.py
--rank-by audio`: a proxy for who is talking, not a judgement — a loud crowd
or a hot mic wins over a quiet subject exactly like the scene ranking does.
`--edl` (1.18, any switch mode) writes the resulting cut list as `cut.py
--segments`-format `START-END` lines; the camera index for each cut is
already in the JSON `cuts` field (`[[start, end, camera], ...]`), which is
what `--edl` leaves out on purpose — one file for an NLE's cut list, one
field for the camera it came from. The multicam timeline needs no dedicated
project format: each cut is a `render.py` clip (`{"src": ..., "in": ...,
"out": ...}` on that camera's own timeline, shifted by its measured offset),
so a switch list can be re-rendered with different `--min-shot` values by
editing `project.json`'s `clips`, not by inventing a second timeline schema.

### verify.py — real-footage verification kit

For a pacing master, run `verify.py master.mkv --source ORIGINAL --profile editor.json --json`.
Include the same `--protect-ranges` file used at edit time. A failing measurement exits nonzero.
```
verify.py FILES_OR_FOLDERS [--quick] [--report verify.md] [--out DIR --keep] [--seconds 6] [--json]
```
Runs the toolchain on the user's own files (phone HDR, GoPro, OBS, Log, Zoom)
and prints a PASS/FAIL table per step (probe, copy cut, accurate cut, fit,
caption, overlay, look, export, loudness, silence, plus `color --to-sdr` for
HDR and `audio --downmix` for >2 channels). Exit code 1 if anything fails.
Each step runs with `--json`, and a failed one keeps its tool's own `kind`,
`reason`, `message` and `exit_code` (`error` is the one-line table cell); a
completed one carries the tool's `verified`. Steps that do not apply are listed
under the file's `skipped` (`quick`, `no_video`, `no_audio`, `not_hdr`,
`not_multichannel`, `input_unreadable`) and as SKIP rows in the report.
`--overwrite` and `--fast` given to verify.py reach every step, so a rerun into the same
`--out` replaces the earlier outputs. The outputs are kept in `--out`, or with `--keep` alone
in a new folder; either is the result's `out_dir` (`null` when they were deleted).
Run this first when a user hands over footage from a device you have not
seen before, and fix or report what fails.

### look.py — see the result
```
look.py INPUT [--tiles 4x3] [--width 1280] [-o sheet.png]         # contact sheet with timecodes (-o basename -> basename_sheet.png)
look.py INPUT --at 2.5 [--at 7] [-o basename]                     # single frames -> basename_2.500s.png
look.py BEFORE --compare AFTER --at 4 [-o cmp.png]                # side-by-side frame (-o basename -> basename_vs_AFTER_0_4.000s.png)
look.py SOURCE --at 12.5 --compare CUT --compare-at 0 -o start.png # requested in-point beside cut start
look.py INPUT --safe tiktok [--at 3]                              # shade what the app's UI covers
look.py INPUT --guides title,action,4:3 [--at 3]                  # broadcast safe-area outlines
```
`--guides` draws safe-area outlines on the PNG only (look.py writes no video, so a guide never
reaches a delivery): `action` 93 % and `title` 90 % of the frame (SMPTE ST 2046-1), and `4:3` the
centre 4:3 window of a wider frame with SD's 90 % action and 80 % title safe inside it (refused on
a frame that is not wider than 4:3). It combines with `--safe PLATFORM` (the app's own UI zones)
and works on a contact sheet's tiles as on a single frame; the result's `guides` lists them.
`--compare-at` sets the right-hand seek on the comparison file's clock. Repeat it once per
`--at`, in the same order. The default uses each `--at` seek on both sides. Each seek is
checked against its own file's duration (`kind: input` if past the end). A still picture
has one seek position, at zero. `comparisons`
pairs each PNG with its two requested seek times. Inspect the frames to judge the cut.
Outputs PNG. View it with the Read tool (or any image viewer) and judge the
frame like an editor would. Use `--compare` to show before/after to the user. `--safe NAME` (1.14) shades the zones that
destination's own UI covers -- TikTok's description block and like column, the Reels/Shorts
chrome -- on the sheet or the frame, so "is the caption readable" can be answered about the app
rather than about the file. The "wrong aspect" note compares the displayed frame, so a phone
file stored sideways is not flagged when the picture already matches the destination.

