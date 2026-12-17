# Script reference

Every script prints the same information with `--help`; this file exists so the agent can read
several at once. It holds the rules every tool shares and the numbers behind a pass; each tool's
full reference is in a detail file below — open the one for the tool you are about to run.

## Shared flags (every tool)

All scripts accept `--dry-run`, `--json`, `--json-brief` (the same JSON trimmed to `status`,
`output`, `dry_run`, `verified`, a compact `summary` of the output probe — duration_s, width,
height, fps, vcodec, acodec, channels, and lufs when measured — the tool's own keys, and the
count of commands instead of the command lines; it implies `--json`, leaves `--json`'s own output
untouched, and failures print the usual full failure document), `--fast`, `--progress`,
`--timeout SECONDS`, `--overwrite`, `--plan FILE` (the dry run written as a plan document that
`render.py FILE` executes later; `render.py` and `verify.py` refuse it), and `-o OUT` (except
`probe`, `check`, `cropdetect`, `scenes`, `batch` and `verify`, which take none).

Every re-encoding tool and `export.py` also take `--hw`/`--no-hw`: h264/hevc/prores on Apple
VideoToolbox (Apple Silicon only, CRF mapped to `-q:v`); off macOS, SDR h264/hevc on NVIDIA NVENC
when `ffmpeg -encoders` lists `h264_nvenc`/`hevc_nvenc` (CRF+1 as `-cq`); AV1 stays on the CPU.
A job VideoToolbox or NVENC itself refuses (the encoder cannot open, or its compression session
fails) is re-encoded on the CPU and reported in `hw.fallback`/`hw.notes`; any other failure is
not retried. A GPU encode adds a `notes` line that its quality is not CRF-equivalent.
`FFMPEG_SKILL_HW=1` makes it the default for every tool except `export.py`, whose delivery
presets need `--hw` itself; `render.py`/`batch.py --hw`/`--no-hw` apply to every stage, export
included; results name the `encoder` that ran.

Every editing tool that re-encodes (not `export.py`, whose preset decides the codec) also takes
`--codec h264|hevc|av1|prores` (default x264 for SDR, x265 Main10 for HDR) and `--quality N`
(CRF scale, default 18 — 30 for `proxy.py`; up to 63 for av1; ignored by prores). `--crf` was
removed from these tools in 2.0 (it was `--quality`'s alias); `export.py` keeps its own `--crf`,
which is not an alias, and has neither `--codec` nor `--quality`; a `render.py` project cannot
choose a codec either. `--codec hevc` on SDR writes 8-bit BT.709 HEVC (`hvc1`); `av1` uses
SVT-AV1 (libaom fallback); `prores` is 422 HQ and needs an explicit `-o NAME.mov` (or `.mkv`);
`h264` refuses an HDR source (`kind: input`, run `color.py --to-sdr` first). `--codec av1`/
`prores` with no encoder for it refuses `kind: missing_tool`, `error.reason: encoder_missing`;
when the encoder list could not be read at all, `kind: ffmpeg`, `encoder_list_unreadable`.

Every tool refuses (`kind: input`, `error.reason: output_exists`, before anything runs) to
replace an existing output unless `--overwrite` is given. Refusals carry `error.reason` and
`error.details` (the facts behind the message; `contract --json` → `json_output.error_reasons`).
What a run decided on its own — a stale output lock taken over, no lock possible, a plan input
nobody fingerprinted, an odd-sized frame scaled to even, subtitle streams dropped on a retry
(with the first attempt's error), a font substituted, a measurement skipped under `--dry-run`,
an encoder list that could not be read, an invalid `FFMPEG_SKILL_TIMEOUT`, and every `warning:`
line — is in `diagnostics: {warnings, fallbacks, skipped}` as well as on stderr (codes:
`contract --json` → `json_output.diagnostic_codes`). Tools that draw text (`overlay.py --text`,
`graphics.py`, `caption.py`, `grid.py --label auto`) report
`font_used: {asked, file, family, how, substituted}`. A subtitle/data track a re-encode does not
carry is reported as `dropped_non_av_streams: true`; the per-tool detail says when each tool
keeps, converts or drops it.

`--dry-run` only guarantees nothing is written for writing tools. `probe` is read-only, so `--dry-run` changes nothing: it still runs ffprobe
(and with `--analyze`, ffmpeg to sample picture levels); `check`/`sync`/`multicam`/`scenes`/
`cropdetect`/`report`/`silence`/`loudness`/`stabilize` still run their ffmpeg/ffprobe
measurements (a dry-run plan rests on real numbers; they just don't write the final artifact);
`overlay` measures a multi-line `--text`'s lines on FFmpeg 8.0, 8.0.1 and 8.1.0; `metadata` with
`--auto-chapters` and `cut` with `--snap beats` decode the input for their measurement;
`render` and `batch` run each stage or step as its own dry run (so a measuring stage measures an input that exists); `verify` accepts the flag but
ignores it entirely (its document says `dry_run: false` and a note says so). Exact per-tool
semantics: `contract --json`'s `dry_run` field (or `docs/contract.md`).

## File names and unusable inputs (every tool)

A still whose name holds a `%` (`a%20b.png`, `logo%d.png`) is read as that one file, never as a
numbered sequence. A relative path with a colon given to `--srt`, `--ass`, `--lut`, `--font-file`
or `--fonts-dir` works as written (`./a:b.srt`, `a:b.srt`). An input whose name starts with `-`
is read as a file: pass it after `--` or as `./-name.mp4`; an output starting with `-` is refused
(`output_looks_like_option`; pass `./NAME`). For the primary media input, before ffprobe runs:
`kind: input` with a hint, `input_is_directory`, `input_empty` (0 bytes) or
`input_permission_denied` (the file or a directory on the way to it is not readable; a path that
is not there is "input not found"); `input_not_media` comes after, when ffprobe cannot read it.
A side file (`--lut`, `--srt`, a font) is checked by its own flag, and a tool's own preflight
(`render.py`'s project and template inputs, `join.py --list`) runs before this one; either may
word the same problem differently, without these reasons. For the output, before ffmpeg runs:
`output_extension_missing` and `output_extension_unknown` (an extension the installed FFmpeg
has no muxer for, such as `out.xyz`; a command that names its format with `-f` is exempt).

## Time grammar (time-taking flags except audio bed starts)

One parser, `time_arg()`, behind every `--start`, `--end`, `--at`, `--from`, `--duration`,
`--segments`, cue file and project field: seconds (`12.5`), `mm:ss(.fff)` (`1:30`),
`hh:mm:ss(.fff)` (`00:01:30.250`; a comma also works, as in SRT). A four-part `hh:mm:ss:ff` is
SMPTE non-drop-frame timecode at the source's frame rate; append `@fps` (`00:01:02:15@29.97`) to
name the rate yourself, which is the only way for a tool with no input file (`caption.py --text`
without a video, and `--fps` there). A four-part value with no fps anywhere is `kind: input`
naming the flag, as is a field that is not a plain number (`1:-30`, `0:1e1`) or minutes or
seconds of 60 or more (`1:90`; the first field is not bounded, so `90:00` is 90 minutes; an
`.srt` file's own times are read as FFmpeg reads them). Nothing else about times differs between
tools. `audio.py --music-start` and `--effects-start` instead take numeric seconds only.

## Verdict thresholds (what passes)

The numbers behind `verified`, `check.py`'s PASS/WARN/FAIL rows and the cuts the tools make. A
result also carries the tolerance it used in each `verification[]` step (`tolerance`, since 2.18).
Every row names the constant or flag it comes from, and a test holds the table to it
(`test_the_thresholds_table_matches_the_code`).

<!-- thresholds:start -->
| what | value | source | used by |
|---|---|---|---|
| true peak may exceed the dBTP ceiling by | 0.1 dB | `_platforms.TP_TOLERANCE_DB` | `loudness.py`, `check.py`, `export.py` |
| a normalised file is on its `-I` target within | 1.0 LU | `loudness.LUFS_TOLERANCE` | `loudness.py` |
| a levels pass keeps the sound's length to (or one AAC frame, 1024 samples, if longer) | 0.03 s | `loudness.AUDIO_LENGTH_TOLERANCE` | `loudness.py` |
| a joined picture is as long as the clips less the transitions, to (frames) | 1.5 | `join.DURATION_TOLERANCE_FRAMES` | `join.py` |
| ... and at least | 0.05 s | `join.DURATION_TOLERANCE_MIN` | `join.py` |
| the picture and the sound end together, beyond the gap the inputs had, to | 0.25 s | `_common.emit.STREAM_LENGTH_TOLERANCE` | `cut.py`, `join.py`, `export.py` (`stream_lengths`) |
| every kept stream decodes at least one frame in its first and its last | 1.0 s | `_common.emit.DECODE_WINDOW_SECONDS` | `cut.py`, `join.py`, `export.py` (`decode`) |
| a lossless cut may land this far from the asked time before it re-encodes | 0.5 s | `cut.py --tolerance` | `cut.py` |
| silence is sound at or below | -35 dBFS | `silence.py --threshold` | `silence.py` |
| ... lasting at least | 0.6 s | `silence.py --min-silence` | `silence.py` |
| a removed silence is digital silence when 99% of it sits at or below | -90 dBFS | `silence.DIGITAL_SILENCE_DB` | `silence.py` (`silence_kinds`) |
| a cut is flagged when the level around it is within this much of `--threshold` | 10 dB | `silence.CUT_SOUND_MARGIN_DB` | `silence.py` (`cut_warnings`) |
| a track is silent when its peak is at or below | -50 dBFS | `_common.probe.SILENT_PEAK_DBFS` | `check.py`; the `--silence-threshold` default of `join.py`, `audio.py`, `waveform.py` |
| a filler word longer than this is a held vowel, kept | 1.2 s | `_common.decision.FILLER_MAX_WORD` | `silence.py --filler` |
| a pause this long between two tokens of an unspaced script is a word boundary | 0.1 s | `_common.decision.FILLER_BOUNDARY_GAP` | `silence.py --filler` |
| `--content` black: WARN above this share of the duration | 0.10 | `check.BLACK_WARN` | `check.py --content` |
| `--content` black: FAIL at this share | 0.95 | `check.BLACK_FAIL` | `check.py --content` |
| `--content` black: a pixel is black below this share of the luma range | 0.10 | `_common.probe.CONTENT_BLACK_PIX_TH` | `check.py --content` |
| `--content` black: a black run shorter than this is not counted | 0.1 s | `_common.probe.CONTENT_MIN_SPAN` | `check.py --content` |
| `--content` frozen: WARN when the longest span is above this, or above 30% | 3.0 s | `check.FROZEN_WARN_S` | `check.py --content` |
| `--content` frozen: FAIL when one span covers this share | 0.95 | `check.FROZEN_FAIL` | `check.py --content` |
| `--content` frozen: a picture unchanged for at least this long is frozen | 0.5 s | `_common.probe.CONTENT_FREEZE_MIN` | `check.py --content` |
| `--content` frozen: frames this close count as unchanged (freezedetect noise) | -60 dB | `_common.probe.CONTENT_FREEZE_NOISE` | `check.py --content` |
| `--content` silence: WARN above this share below the silent level | 0.50 | `check.SILENCE_WARN` | `check.py --content` |
| `--content` silence: FAIL at this share | 0.95 | `check.SILENCE_FAIL` | `check.py --content` |
| `--content` silence: a silent run shorter than this is not counted | 0.5 s | `_common.probe.CONTENT_SILENCE_MIN` | `check.py --content` |
| `--content` dropout: a gap of sound at or below | -80 dBFS | `_common.probe.CONTENT_DROPOUT_DB` | `check.py --content` |
| ... between (s) and 1 s long, with sound on both sides | 0.02 s | `_common.probe.CONTENT_DROPOUT_MIN` | `check.py --content` |
| `--levels`: FAIL when one frame has more than this share of its luma (or of its chroma) samples out of the legal range | 1.0 % | `check.py --levels-tolerance` | `check.py --levels` |
| `--legalize`: the written file may keep this share of one frame's luma (or chroma) samples out of range (step `legal_levels`) | 1.0 % | `color.LEGALIZE_TOLERANCE_PCT` | `color.py --legalize` |
| a beat grid below this confidence is not snapped to | 0.5 | `_common.decision.BEAT_MIN_CONFIDENCE` | `cut.py --snap beats`, `scenes.py --beats` |
<!-- thresholds:end -->

Delivery targets per platform (`scripts/_platforms.py`). A file passes loudness within the
platform's tolerance of its target, and true peak at or below its ceiling plus 0.1 dB. The
maximum length (and the file size `check.py` reads from the same table) is an upload limit: the
table's as of `_platforms.UPLOAD_LIMITS_AS_OF`, guidance rather than a requirement, because
platforms change it and whoever uploads checks the current one. `check.py` WARNs over it;
`export.py` trims to it unless `--allow-long` and holds the written length to it with no tolerance.

<!-- platforms:start -->
| platform | loudness | tolerance | true peak | max duration |
|---|---|---|---|---|
| `tiktok` | -14 LUFS | ±2 LU | -1 dBTP | 600 s |
| `reels` | -14 LUFS | ±2 LU | -1 dBTP | 90 s |
| `shorts` | -14 LUFS | ±2 LU | -1 dBTP | 180 s |
| `youtube` | -14 LUFS | ±2 LU | -1 dBTP | 43200 s |
| `youtube-hdr` | -14 LUFS | ±2 LU | -1 dBTP | 43200 s |
| `youtube-av1` | -14 LUFS | ±2 LU | -1 dBTP | 43200 s |
| `x` | -14 LUFS | ±3 LU | -1 dBTP | 140 s |
| `linkedin` | -14 LUFS | ±3 LU | -1 dBTP | 600 s |
| `facebook` | -14 LUFS | ±3 LU | -1 dBTP | 14400 s |
| `podcast` | -16 LUFS | ±1 LU | -1 dBTP | — |
| `broadcast` | -23 LUFS | ±1 LU | -1 dBTP | — |
| `custom` | — | ±2 LU | -1 dBTP | — |
<!-- platforms:end -->


## Tools

- `probe.py` — inspect; `cut.py` — cut / join segments (lossless, accurate, smart, word-timed, beat-snapped)
- `fit.py` — target duration and/or aspect, an exact box, rotate/flip; `crop.py` — alias of `fit.py --rect`; `cropdetect.py` — measure black bars
- `deinterlace.py`, `denoise.py`, `redact.py` (blur/pixelate/delogo a known rectangle), `sphere.py` (360 viewport), `straighten.py` (arbitrary-angle rotate), `insert.py` (still to timed silent clip, Ken Burns), `background.py` (solid/gradient/transparent clip), `reverse.py`, `stabilize.py` (vidstab), `sequence.py` (image sequence to video)
- `waveform.py` — audio visualization, audiogram, cut-review PNGs; `freeze.py` — hold a frame; `pad.py` — timeline padding; `speedramp.py`; `loop.py`; `broll.py` — cut away and come back; `metadata.py` — chapters and tags, streams copied; `grid.py` — composite clips into a grid
- `silence.py` — remove dead air / jump cuts / filler words; `join.py` — concatenate with transitions, J/L cuts or stream copy
- `render.py` — the whole edit in one project.json; delivery templates — one command per destination (`--template`)
- `scenes.py` — scene changes, highlights, beat grid, find when a phrase is said; `check.py` — pre-delivery compliance and change-scope comparison; `batch.py` — same recipe over a folder, cached
- `caption.py --transcribe` — optional local speech-to-text; MCP server — the toolkit for any MCP client; `graphics.py` — motion-graphics templates; `brand.json` — fonts, colours, logo, margins; `report.py` — HTML delivery report; `multicam.py` — align cameras and switch; `verify.py` — real-footage verification kit; `look.py` — see the result
- `caption.py` — subtitles (static, animated, karaoke, burn or mux); `overlay.py` — logo, image, title, video picture-in-picture, chroma key
- `sync.py` — offset detection, alignment, drift correction; `color.py` — HDR to SDR, LUTs, correction, legalize, colour tags, Dolby Vision
- `audio.py` — clean-up, music/effects beds, ducking, pan, EQ, gain envelope, layout, multi-track; `loudness.py` — EBU R128 normalisation and measurement; `export.py` — delivery presets; `proxy.py` — low-bitrate proxy

## Detail Files

- `references/scripts-probe-cut.md` — probe.py and cut.py in full. Open with `muse.read` before cutting.
- `references/scripts-fit-picture.md` — fit.py, crop.py, cropdetect.py, deinterlace.py, denoise.py, redact.py, sphere.py, straighten.py, insert.py, background.py, reverse.py, stabilize.py, sequence.py. Open with `muse.read` before reframing or a picture fix.
- `references/scripts-clip-tools.md` — waveform.py/audiogram, freeze.py, pad.py, speedramp.py, loop.py, broll.py, metadata.py, grid.py. Open with `muse.read` for those tools.
- `references/scripts-silence-join.md` — silence.py (including filler lists) and join.py in full. Open with `muse.read` before removing pauses/fillers or joining clips.
- `references/scripts-render.md` — render.py projects in full. Open with `muse.read` before a multi-step render.
- `references/scripts-templates-scenes.md` — delivery templates and scenes.py. Open with `muse.read` for a template delivery or scene/beat analysis.
- `references/scripts-check-batch.md` — check.py and batch.py in full. Open with `muse.read` before delivery checking or folder batches.
- `references/scripts-transcribe-graphics.md` — caption transcription/ASR, MCP server, graphics.py, brand.json, report.py, multicam.py, verify.py, look.py. Open with `muse.read` for transcription, graphics, branding or visual review.
- `references/scripts-caption.md` — caption.py in full. Open with `muse.read` before caption work.
- `references/scripts-overlay-sync-color.md` — overlay.py, sync.py, color.py. Open with `muse.read` for overlays, sync or colour work.
- `references/scripts-audio.md` — audio.py in full. Open with `muse.read` before audio mixing or clean-up.
- `references/scripts-loudness-export.md` — loudness.py, export.py presets, proxy.py. Open with `muse.read` before loudness or delivery export.
