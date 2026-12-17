# Script reference — Captions

caption.py in full: burn vs mux, margins and safe zones, fit-size, wrapping/phrase rules, emoji, fonts by script, animate/karaoke, multi-language tracks, side files. Open before caption work. `--help` on the script lists every flag.

### caption.py — subtitles (static, animated, karaoke)
```
caption.py INPUT --srt FILE[:LANG] | --ass FILE | --text CUES.txt [--write-srt OUT.srt]
           [--mode burn|mux] [--srt FILE:LANG ...] [--track-title T ...] [--default-track LANG]
           [--audio-stream N] [--fps N] [--lang XX] [--offset TIME]
           [--max-lines N] [--min-duration S] [--wrap phrase|measured]
           [--font NAME] [--fonts-dir DIR] [--size N] [--color RRGGBB] [--outline N] [--outline-color RRGGBB]
           [--fit-size auto|on|off] [--min-size N] [--fit-size-scope file|cue]
           [--bold] [--box] [--position bottom|top|center|top-left|...] [--margin N]
           [--animate none|fade|pop|slide] [--karaoke [--highlight-color RRGGBB]] [--write-ass OUT.ass]
           [--emoji auto|color|png|mono|none] [--emoji-assets DIR] [--emoji-scale 1.0] [--emoji-max 60] [-o OUT]
caption.py --text CUES.txt --write-srt OUT.srt        # generate the SRT only
```

A burned caption's `placement` is the union of its cues' boxes (rendered at the middle of each, at most 12 cues and always the longest), `touches_edge` included: a caption that runs off the frame reaches left and right (#547). `legibility` stays in `unverified`.
**Side files and `--overwrite` (2.2.4).** The files caption.py writes besides the
video -- the `.srt` from `--text`/`--transcribe` (or `--write-srt`), the generated
`.ass` (or `--write-ass`), `<output>_adjusted.srt`, `<output>_offset.ass` -- are
refused like the video when they already exist, all named together, before speech
recognition and before the first write, dry runs included; `--overwrite` replaces
them. A hand-corrected transcript next to the output is never replaced silently.

**Caption margins (1.17.2).** `--margin` is the **vertical** distance from the
edge, in ASS units against the 288-line script grid (default 30; with
`--platform` it becomes that destination's `safe.top`/`safe.bottom`, e.g. 22 %
of the frame height = 63 units for TikTok's description bar). It is the ASS
Style's `MarginV` and nothing else. The **side** margins come from the
destination's horizontal safe zone — `safe.left` / `safe.right` in
`scripts/_platforms.py`, 6 % and 17 % for TikTok, so a line stays off the
like/share rail — and with no `--platform` from the conventional
`(1 - SAFE_WIDTH_FRACTION)/2 = 5 %` border per side. The wrapper and `--fit-size`
measure against exactly that column (`play_w - MarginL - MarginR`), so the line
breaks the ASS states are the line breaks libass draws.

Before 1.17.2 `--margin` was written into `MarginL` and `MarginR` too: at TikTok
geometry that left a 240 px column on a 1080-wide frame and libass stacked one
word per line while the tool reported no wrap at all. The `subtitles`/
`force_style` burn path (no `--animate`/`--karaoke`) only ever set `MarginV` and
is unchanged.

**`--fit-size` (1.17): the size is fitted before a cue is split.** At the TikTok
caption size (24 ASS units against the 288-line script grid) a line has about
six em, so an ordinary sentence needs four lines — and `--max-lines 2` then cut
it into consecutive cues, so half of it arrived late. That was the size, not the
breaker. `--fit-size` walks the size down until every cue wraps within
`--max-lines`, and only then lays the cues out.

- `auto` (default) shrinks only a size the *skill* chose. An explicit `--size`,
  or a `brand.json` `styles.caption.size`, is a statement about the look and is
  never overridden.
- `on` always fits, `--size` or not. **`off` is 1.16.1 exactly, byte for byte**
  (a pinned ASS fixture asserts it).
- `--min-size` is the floor, default `ass_units(0.045) = 13` — **4.5 % of the
  frame height**, one floor for every destination (87 px of type on a 1920-tall
  frame, above the ~3.5 % where mobile legibility and the platforms' own caption
  UIs bottom out). Nothing per-platform is measured, so nothing is claimed.
- `--fit-size-scope file` (default) uses one size for the whole file; `cue`
  writes a per-cue `{\fsN}` override. A size that changes from cue to cue reads
  as a mistake, so it is opt-in — it exists for the one outlier cue that would
  otherwise shrink a ten-minute file. Each cue is laid out at the size it will
  be **drawn** at: a cue drawn larger has a narrower line in em, so wrapping
  everything to the file-wide budget and then drawing some cues large would put
  lines off the side of the frame.

The text is **never** touched: this skill does not rewrite, shorten or
paraphrase a caption to make it fit. Below the floor the cue is split exactly as
before and `fit_exhausted: true` says so, with `--min-size` named as the flag
that would go smaller and `|` as the manual break. `--min-size` above `--size`
is a `kind: input` refusal. `--mode mux` is unaffected: soft subtitles carry no
size, so a muxed track is neither fitted, wrapped nor split (a player wraps it at
the size it draws it; through 3.8.7 it was wrapped at the burn-in size), and
`--max-lines` or `--wrap measured` with `--mode mux` is refused.

Results, alongside the existing caption stats:
`fit_size`, `size_requested`, `size_used`, `size_floor`, `size_pct_height`,
`shrunk`, `fit_scope`, `fit_exhausted`, and `size_source` (`input` or
`platform-frame`).

**"caption text unchanged" (1.17.1).** When the drawn text equals the cues that
were handed in — nothing transcribed, no cue dropped, no cue *split* across two
consecutive cues and no glyph stripped by `--emoji none` — the summary says
`caption text unchanged: the cues were burned exactly as given (line breaks,
timing and type size only)` and the result carries `text_unchanged: true`. It is
the honest sentence for a report, made automatic: only the line breaks, the
timing and the type size ever move, and those do not count as a change. The key
is burn mode only; `--mode mux` never touches the text and omits it.

**Cues that can be seen (2.2.6).** A burn counts the cues it actually draws:
`cues_burned` (non-blank, overlapping `[0, duration]`) and `cues_outside`
(non-blank, wholly after the end or before 0) in the `caption` block, with a
warning note naming the outside count. When no cue is visible — the only cue
starts after the video ends, every cue is blank, or an `--ass` file has no
`Dialogue` lines — the run is refused with `kind: input` (`no cue falls inside
the video (0–3.0 s); first cue starts at 10.0 s`, `every cue is blank`), dry
runs included. `waveform.py --srt` passes the refusal on. `graphics.py` and
`overlay.py` treat whitespace-only `--title`/`--name`/`--text` as missing.

Under `--dry-run`/`--plan` on an input that does not exist yet there is no
geometry to measure. With `--platform` the destination's own frame is used —
that frame *is* what the real run will have, so the planned `FontSize` is the
one the run will burn. Without a platform nothing can stand in for the frame
and `size_used` is `null`, rather than presenting the requested size as a
fitted one. It is `null` too under `--transcribe --dry-run`, where there are no
cues to fit yet. `--fit-size-scope cue` sizes each cue only on the generated-ASS
route (`--animate`, `--karaoke`, emoji overlays); a plain SRT burn draws one size
and reports `fit_scope: file` with a note. With a caller's own `--ass` the file sets its
sizes itself, so `fit_scope` is `null` with a note.

| ASS size | px on 1920 | % frame h | em per line |
|---|---|---|---|
| 24 (default) | 160.0 | 8.3 % | 6.08 |
| 19 | 126.7 | 6.6 % | 7.67 |
| 16 | 106.7 | 5.6 % | 9.11 |
| 13 (floor) | 86.7 | 4.5 % | 11.22 |

Text cue format, one per line: `0:00-0:03 Hello`, `00:00:03.500 --> 00:00:06 Two | lines`,
or `00:00:03:15 --> 00:00:06:00 SMPTE non-drop-frame timecode` (`hh:mm:ss:ff`, frame count
converted with `--fps`, or the input video's own fps when `--input` is given and `--fps` is
not). An `@fps` suffix on a cue boundary overrides that rate. Use `hh:mm:ss;ff` for drop-frame
labels at 29.97 or 59.94 fps. An invalid or skipped drop-frame label is refused. If the cue rate
differs from the probed input rate, `caption_timecode_rate_mismatch` names the affected boundary
and the estimated time difference when the input has a stable frame rate and the label is
valid at that rate. Use seconds or
word-level timestamps from a transcript when the source has a variable frame rate.
Lines without a time run for `--auto-seconds` (3 s) after the previous cue. `|` is a line break.
For Hebrew, Arabic and other right-to-left cues, generated styles use libass's
whole-line bidirectional layout so edge punctuation and karaoke retain their reading order.
An authored `--ass` file uses the styles in that file.
`--animate`/`--karaoke` generate a styled ASS (PlayRes = video size) from the
SRT/text cues: `pop` is the short-form "bouncy" entrance, `--karaoke` fills each
word from `--color` to `--highlight-color` across the cue; `--karaoke-timing
energy` (default) follows the speech loudness in the audio, `even` splits the
cue equally (word timing is derived, not transcribed). SRT markup in the cues is styled the
way ffmpeg's own SRT route styles it: `<i>` `<b>` `<u>` `<s>` and `<font color>` become
ASS overrides and a `{\anN}` keeps its position, measured as no width; any other tag or `{...}`
stays text (escaped), and under `--karaoke` `<font color>` is dropped for the highlight's
colours. The ASS is kept next to the output, so the
user can hand-tune timings and re-run with `--ass`.
Emoji (1.15): `--emoji-assets DIR` is a directory of PNGs named by code point
(`1f389.png`, `1f1ef-1f1f5.png`, `1f469-200d-1f4bb.png` — the Twemoji
convention; Noto Emoji's `emoji_u1f389.png`, `emoji_u0031_20e3.png` are found too), also read from `brand.json` `styles.caption.emoji_assets` and
`FFMPEG_SKILL_EMOJI_ASSETS`. With one, the cue text keeps its place in the ASS
with an invisible placeholder reserving the emoji's box and each PNG is
composited on top (`--emoji-scale` sizes the box, `--emoji-max` caps the count).
Without one the run still succeeds and says `emoji: {"mode": "mono"}` plus a
warning; `--emoji none` strips them; `--emoji color` insists on a colour-capable
libass and refuses otherwise. An emoji is what Unicode draws as one by default: a text
symbol such as `♪ ✓ ★` is never one, and `♥ ✔ ☺` only with VS16 (`♥️`) or a skin tone
after them; the font draws the rest. Nothing is ever downloaded. What this machine can
do: `doctor --json` → `.fonts.emoji`. Details: `references/gotchas.md#emoji`.

Readable by default (1.12, rebalanced in 1.15): every cue is wrapped to the safe area — the
frame width minus the two side margins below, 90 % of it without a `--platform` — at the chosen
`--size`, measured per script — CJK and Thai count a
full em per character, Latin per character from a table read off DejaVu Sans (so
an all-caps line measures as wide as it draws), Cyrillic/Greek about 0.55,
Arabic/Hebrew 0.6, Devanagari 0.7, and a combining mark nothing at all —
breaking between characters for Chinese and Japanese (a katakana word stays whole) and at
spaces otherwise (Korean included: it is written with spaces between words, and a space
that stood at a break is kept when a later pass moves the break), but never between a
character and the combining marks that belong to it (Devanagari matras, Arabic and Hebrew points). Thai (1.16.1) is never
broken inside a run: it writes no space inside a phrase and the wrapper has no
dictionary, so the break goes where you put a space or a `|`, and a run with
none stays long on its own line — `caption.py` counts such lines as `overlong`
and says so. A cue that would need more than `--max-lines` (default 2) is split
into consecutive cues sharing its time; a cue shorter than `--min-duration`
(default 1.0 s) is held longer, never past the next cue's start or the end of
the picture (a cue that runs past it ends there, with a note); `--offset
TIME` shifts every cue (seconds, `mm:ss`, `hh:mm:ss.ms` or `hh:mm:ss:ff`, a
leading `-` for earlier) for `--text`, `--srt` and `--ass`. One `cues:` info line reports what changed;
with `--ass`, `caption.ass_shifted` / `ass_unshifted` count the Dialogue lines moved and those whose
timestamps could not be read (copied as they were), and `ass_malformed` the lines that could not be
read at all and are not counted as cues (each above 0 is a warning). A file you passed in is
never edited: the adjusted copy is written next to the output
(`<out>_adjusted.srt`, `<out>_offset.ass`) and burned instead — under `--dry-run`
/`--plan` the planned command names that same copy and the plan says where it
comes from, but nothing is written until the real run. `--min-duration` and
`--offset` also work with `--write-srt` alone; `--max-lines` does not, because
wrapping needs the input video's real frame size.

Phrase-aware breaking (1.16), `--wrap phrase` (default) — four rules over the
break positions that already fit, so a line is never widened and the line count
never changes: **R1** never inside a word, and a hyphenated token may break only
after its hyphen (never after a non-breaking `‑`, nor a leading/trailing
one); **R2** no line that is a lone digit, one or two punctuation characters, or
a single kana, checked at every boundary rather than only the last; **R3** for
Japanese and Chinese, a break is preferred after `。、！？」』），；：` and (Japanese
only) after a particle — a particle attaches to the word before it, so kinsoku
forbids opening a line with one — discouraged between a kanji stem and its
okurigana, and forbidden before a small kana, `ー`, a closing bracket or the
fullwidth `，；：．` (and after an opening bracket); in `phrase` mode the first
fill does not take such a break either while a permitted one fits, so a cue of three or more lines, and each
piece of a cue split past `--max-lines`, keeps the punctuation on the line it
ends; **R4**
for en/es/pt/fr/de/it, an article or preposition is kept with the phrase it
governs: the break before it is preferred and the break after it penalised (a
frozen table, matched case-folded; `--lang`, else the script detector, picks the
set, and with no language the union of the six is used). `--wrap measured` is 1.15's
width-only wrap exactly, kept so an older split can be reproduced. The result's
`caption` object carries the layout counts plus `wrap` and `phrase_breaks`.
For Chinese cues, phrase wrapping keeps a short list of common two-character words,
including `视频`/`視頻`, `效果` and `功能`, on the same line when they fit.
This list works in Simplified and Traditional captions, including when the script is
inferred. Use manual line breaks for other words that should stay together.
graphics.py (`references/scripts-transcribe-graphics.md`) takes the same flag for the labels that can hold more than one line
(the hook card, the meme lines, the sticker chip). The breaker never rewrites,
shortens or translates the text: a cue that cannot fit `--max-lines` is split
into consecutive cues, as it always was.

Several languages in one file (1.16): `--srt` is repeatable and each file may
carry a `:lang` suffix — `--mode mux --srt en.srt:en --srt ja.srt:ja --srt
es.srt:es -o ep.mkv` writes one deliverable with three language-tagged,
toggleable streams and copies the video and audio bit for bit. The suffix splits
on the last colon, and only when the tail is a BCP-47-shaped code *and* the whole
token is not itself a file on disk, so `C:\subs\en.srt` and a file named
`a:b.srt` are never mangled; a single `--srt` with no suffix still takes
`--language` (in a mux only: a burn reads `--language` as the script and wrap
hint, not as a track tag). `--offset` shifts every added track (each later one as a
`<output>_trackN.srt` copy); `--min-duration` lengthens the first `--srt`'s cues
only, and a note says so when it changed them. `--track-title` names a track (repeated in `--srt` order;
otherwise a frozen display-name table, and a code the table does not know gets
the code itself — never a guessed or translated name), `--default-track LANG`
marks one for auto-selection. Every other new track is explicitly marked *not*
default, because ffmpeg otherwise flags the first one itself -- so with no
`--default-track` a Matroska file really does leave every track off. Two tracks with the same code, a
code that is not BCP-47-shaped, a `--default-track` no track carries, and more
than one `--srt` with `--mode burn` are all refused. **Container note:** `.mp4`
and `.mov` accept several `mov_text` tracks but many players show only the
first, and MPEG-4 stores an ISO-639-2 code — a two-letter one is silently
dropped, so this tool converts it (`en` → `eng`); Matroska keeps the code you
give. Past two tracks in an MPEG-4 container the result carries a note
recommending `.mkv`. Two further MPEG-4 limits are reported rather than papered
over: it has no per-track title the muxer writes back (so `tracks[].title` is
`null` there, with a note) and it always enables its first subtitle track
whatever disposition is asked for (so that track is reported `default: true`,
again with a note). `.mkv` has neither limit. The result gains `tracks` and `subtitle_tracks`; check.py
prints an informational `subtitles` row (WARN for an untagged stream, never
counted in `failed`). The skill never translates and never generates a second
language.

Fonts by script (1.12): with no `--font` and no font named in your brand file, the
script of the cue text (Japanese, Chinese, Korean, Arabic, Hebrew, Devanagari,
Bengali, Gurmukhi, Gujarati, Tamil, Telugu, Kannada, Malayalam, Sinhala, Thai,
Lao, Khmer, Myanmar, Cyrillic, Greek) picks a font file
that covers it, logged as `font: <file>
(covers ko)`. Han-only text is read as Chinese unless `--lang ja|ko` (or
brand.json `"lang"`) says otherwise; `--language` is the same flag, and still
tags the subtitle stream under `--mode mux` and sets `--transcribe`'s language.
No font for the script fails the job (`kind: input`) instead of rendering boxes
— but only when fontconfig answered: with no working `fc-list` the coverage is
`unknown`, and the job runs with the font as given behind one info line. An
explicit font is always kept, with an info line when it does not cover the text;
`--fonts-dir` is searched first and checked with `fc-scan`, and a directory that
does not cover the script gets one line and a font resolved by script anyway. A directory
with no face named `--font` leaves libass to fontconfig, and `font_used` reports what
fontconfig resolves (`substituted: true` only when that is another family); one holding the
family only in other styles than the one asked names no `file`, with a note. `doctor --json` `fonts.scripts` lists what this machine can render. See
`references/gotchas.md#fonts-by-script` (RTL: use captions, not drawtext).

`--karaoke` uses real per-word timings when the transcript has them (a whisper
`<stem>.json` or `<stem>.words.json` next to the SRT, `{"segments": [{"words":
[{"word", "start", "end"}]}]}`); otherwise `--karaoke-timing` decides. The
highlight waits for the first word (the silence before it is an empty `\k` in
`sweep`, an event with no active word in `word`), and `--offset` moves the word
timings with the cues. With `--karaoke-style word` each word is its own event, and
`--animate` is spread over them as the cue's one envelope: it fades in at the
first event and out at the last, and a slide or a pop carries on across them.
`--animate slide` ends on the line's own anchor (`--position`, a cue's `{\anN}`,
the side margins).

`--mode burn` (default) renders subtitles into the picture and always
re-encodes both streams. `--mode mux` copies video and audio untouched and
adds the SRT as a separate, player-toggleable subtitle stream instead —
takes only a plain SRT (`--srt`/`--text`/`--transcribe`, not `--ass`, since
styling has no soft-subtitle equivalent) and no `--animate`/`--karaoke`. The
subtitle codec follows the output container: `mov_text` for `.mp4`/`.m4v`/`.mov`,
`srt` for `.mkv`, `webvtt` for `.webm`.
`--audio-stream N` (default 0, the first track) picks which audio stream of a
multi-track input (dubbed languages, M&E stems) is kept — applies to burn's
re-encoded audio, mux's stream-copied audio, `--transcribe`'s speech-to-text
source, and karaoke's energy-timing analysis alike, so all four agree on the
same track instead of each silently defaulting to whichever one ffmpeg's own
stream selection would have picked.

