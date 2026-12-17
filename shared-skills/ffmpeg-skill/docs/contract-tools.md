# ffmpeg-skill contract: ToolSpec, dry run, plans and repeatability

Detail file for `contract.md`. Open it for a ToolSpec field's exact meaning, dry-run exceptions, `--codec`/`--quality`/`--hw`/`FFMPEG_SKILL_ENCODE` resolution, `--plan` execution, audition/preview/timing objects, repeatability, `provides` and `capability_map`.

## Skill

```json
{
  "contract_version": "2.0",
  "deprecated": [{"what": "running on Python 3.10 (the requirements.python floor)", "since": "4.38.0",
                  "replacement": "Python 3.11 or later", "removed_in": "5.0.0", "where": "behaviour"}],
  "removed": [{"what": "...", "since": "1.10.0", "replacement": "...", "removed_in": "2.0.0", "where": "cli | json | mcp | behaviour"},
              {"what": "running on FFmpeg 5.x (the requirements.ffmpeg floor)", "since": "2.14.0", "replacement": "FFmpeg 6.1 or later; ...", "removed_in": "3.0.0", "where": "behaviour"}],
  "skill": {"id": "ffmpeg-skill", "version": "4.40.16", "execution_mode": "local", "kind": "execution",
            "entrypoints": {"cli": "...", "mcp": "...", "contract": "...", "doctor": "..."},
            "not_provided": ["AI reasoning", "decisions", "production plans", "project IR", "approvals", "network access", "transcription engine"]},
  "requirements": {"python": ">=3.10 (standard library only)", "ffmpeg": ">=6.1", "ffprobe": ">=6.1",
                   "node": ">=16 (npx installer only)"},
  "execution": {"shell": false, "arbitrary_executables": false, "network": false,
                "model_downloads": {"when": "...", "in_process": {"faster-whisper": "..."},
                                    "child_process": {"parakeet-mlx": "...", "openai-whisper": "..."},
                                    "none": ["whisper.cpp", "parakeet.cpp"], "offline": "..."},
                "input_mutation": false}
}
```

ffmpeg-skill is an execution skill. It measures, transforms and verifies media with
local FFmpeg. It does not reason, plan, decide, or hold a project model; those belong
to the agent that calls it.

## ToolSpec

One entry per tool under `tools`, sorted by id. Tool ids are stable:
`ffmpeg-skill/<script name>` (`ffmpeg-skill/cut`, `ffmpeg-skill/loudness`, …).

| Field | Meaning |
|---|---|
| `id`, `name`, `version`, `executable` | `ffmpeg-skill/cut`, `cut`, skill version, `scripts/cut.py` |
| `examples[]` | `{prompts[], command}` (1.21.0): SKILL.md's own "User says" / "Do" table rows for this tool (for a tool that table does not name, `references/requests.md`'s, #687), machine-readable — `prompts` is the row's phrasing(s), `command` the row's `Do` text with the markdown backticks stripped. Every tool has at least one; parsed from SKILL.md at read time, so it never drifts from the table a person reads |
| `role` | `analysis`, `analysis_and_execution`, `execution` or `verification` (roles table in `contract.md`) |
| `capabilities.required` | ffmpeg components the tool always needs |
| `capabilities.optional[]` | `{capability, when}`: needed only for that flag or input |
| `inputs`, `outputs` | asset kinds consumed and artifact kinds produced, in words |
| `input_schema` | generated from argparse: `properties` keyed by dest with `type`, `cli`, `enum`, `default`, `description`; `required`; `positional` (order); `mutually_exclusive` |
| `output_schema` | what `--json` prints on stdout |
| `supports_dry_run`, `dry_run` | whether `--dry-run` plans without running ffmpeg or writing files |
| `supports_json` | whether `--json` exists |
| `supports_json_brief` | whether `--json-brief` exists (1.11.0): the same success document with `probe` replaced by a compact `summary` (`duration_s`, `width`, `height`, `fps`, `vcodec`, `acodec`, `channels`, and `lufs` when the tool measured one), `commands` replaced by the number of commands run, and the per-step `verification` list dropped (its verdict stays in `verified`; since #682 a step that did not pass stays in it). Tool-specific keys are unchanged, `--json`'s own output is unchanged, and a failure prints the same failure document either way |
| `mutates_input` | always `false`: no tool overwrites its input |
| `stability` | `stable` (the 12 core tools) or `beta` (the other 29); since 4.0.0, see `contract-history.md` |
| `produces_artifact` | writes a file (media, PNG, HTML, EDL) |
| `verification` | `{required, tools}`: which tools to run on the output afterwards |
| `requires_visual_verification` | the picture changed; run `ffmpeg-skill/look` and inspect the PNG |
| `unverified_properties` | 2.18: the output properties this tool does not measure, the same list its results carry as `unverified` (empty when the tool names none) |
| `reencodes_video`, `reencodes_audio` | `"always"` / `"never"` / `"conditional"`, meaning *when that stream is present in the input* — not whether the tool touches the file at all. `"conditional"` tools (`cut`, `export`, `render`, `batch`, `verify`, `caption`, `color`, `join`) carry a `reencode_note` explaining what it depends on — for `caption`, `--mode burn` (default) always re-encodes both streams, `--mode mux` copies both untouched; for `color`, `--strip-dovi` and `--retag` are a stream copy of both (retag only re-encodes if the copy attempt fails or ffprobe still reads the old tags on the copy), while `--to-sdr` / `--lut` / `--correct` always re-encode both; for `join`, `--copy --transition none` copies both, every other join re-encodes both. Several visual tools (`fit`, `overlay`, `graphics`, `multicam`, `silence`) are `"always"` on audio too: this codebase never mixes `-c:v` re-encode with `-c:a copy` in one call, so a caller cannot assume the original audio codec survives just because only the picture changed |
| `audio_only` | accepts an audio-only input (WAV, MP3, M4A, FLAC, OGG, Opus, MKA) |
| `video_required` | refuses an input without a video stream ("input has no video stream") |
| | `scenes` has `audio_only: true` and `video_required: false` after 3.2.0: an audio-only file is one scene, measured by `--beats`, `--audio-peaks`, `--speech` and `--highlights` (result key `audio_only: true`); `--sheet` and `--shots` refuse it. `render` has `audio_only: true` and `video_required: false` since 2.17.4: `--template podcast` and `--template audiogram` take an audio file. `join` has them since 0.9.1: audio-only inputs are joined as audio (no `look` needed then); mixing audio and video inputs is refused |
| `deterministic_inputs`, `idempotency_hint` | see Repeatability |
| `mcp` | the MCP tool name and its positional arguments |
| `alias_of` | only on an alias (4.19, #683): the tool that does its job, e.g. `fit` on `crop` |

### Aliases

A tool folded into another keeps its script, its CLI options, its MCP name and its schema, and is
marked `alias_of` (`_contract.ALIASES`). It is left out of what is advertised: the tool count,
SKILL.md's table, README's Tools section and `tools/list`, full or default. `tools/call` runs it by
name and the 1.x snapshot still pins its arguments. `crop` is the one alias: `crop.py --x X --y Y
--width W --height H` runs the code `fit.py --rect W:H:X:Y` runs and writes the same file. Both
take the box without `--x/--y` (or `X:Y`) as a centred one.


### Batch artifact rules

`batch` writes one artifact per input only when a recipe step names `{out}` (or the recipe is a
render project): a recipe in which no step does (a QC pass of `check.py`/`probe.py`) writes none,
and each `results` row carries `written: false` beside its usual `output` path, which stays a
string (#415).
A step that names no `{out}` and no `-o` of its own but whose `--json` document reports an
`output` (its default output, written beside its input) is refused (`kind: input`,
`error.reason: step_writes_without_out`) and the batch stops at that item: later rows are
`skipped: "recipe_refused"`. Under `--dry-run` nothing is written; a real run has written that one
file, and `error.details.file` names it (#510).


### Verification policy detail

The per-tool verification table itself is in `contract.md` ("Roles and verification").

`requires_visual_verification` is `true` exactly for the tools whose row in that table names `look`:
the tools that make or change a picture. `join` of audio-only inputs and `render`'s audio
templates write no picture, but the flag is per tool, not per run. Audio-only tools and
audio-only inputs never need `look`; the report line is `Look: not needed`. `check`
rows carry `kind: format` (fix it) or `kind: judgement` (decide with the user), and `basis`:
`requirement` (the row can FAIL) or `guidance`. The `duration` and `file size` rows are `basis: guidance`
when their limit is the platform table's upload limit (`scripts/_platforms.py`, dated
`UPLOAD_LIMITS_AS_OF`): over it, or not measurable against it, is WARN with a `reason` naming the
table's date, never FAIL, and does not make `check` exit non-zero. Platforms change upload limits
and whoever uploads checks the current one. A limit the caller states (`--max-duration`, `--max-mb`)
is the caller's requirement: `basis: requirement`, FAIL when over or not measured (with no `--platform`
named, `duration` is WARN as every judgement row is).
The `audio` row FAILs (WARN when no loudness target applies) when the track is present but silent (peak at or below -50 dBFS, from
the loudness pass or, when loudness is skipped, one volumedetect pass). `check --content`
(opt-in; render.py `"check": {"content": true}`) adds `black`, `frozen` and `silence` rows
from one decode pass, `dropouts` (2.17) from one audio-only pass, and `flashes` and `first frame` (2.23) from one
video-only pass and a one-frame decode, and `frame timing` (#574) from the packets' times, no decode; without it the row set is unchanged.
`--compare REF` adds `similarity` (SSIM/PSNR against a reference); with it, `--expect-changed
SPAN[@X,Y,W,H]|none` adds `change_scope`, which FAILs on a change outside the declared spans and when
the two files could not be compared, and WARNs when a declared span did not change. `--expect-audio-changed
SPAN|none` is the sound's side (#442): an `audio_change_scope` row from a windowed difference of the two
decoded tracks (0.1 s windows, same length only), graded the same way, with the `audio_change_scope` document.
`--expect-removed START-END` (#442 phase 3) declares what a cut took out of the reference, which is
then compared with those spans removed; both documents gain `removed`. `--change-grid 32|64|96`
(#442) sets the tiles across (60, 30 or 20 px at 1080p; down is 9/16 of it), each with its own surveyed floor,
and is refused where a tile would be under 30 px (64 needs 1920 px across, 96 needs 2880); `change_scope`'s `tile` names the grid used. `--expect-identity SIZE:MTIME_NS`
adds `identity`, against the `output_identity` every writing tool reports (2.24). `--levels
bt709|ebu-r103` adds `legal levels` (the share of luma and chroma samples outside the legal range,
counted in every frame; FAIL when one frame passes `--levels-tolerance`, 1 %) and the `levels`
document. Thresholds: `docs/design-decisions.md` ("check.py --content", "broadcast legal levels").

### Dry run

`supports_dry_run` is measured, not declared: `tests/test_contract.py` runs every tool whose
`dry_run.ffmpeg_execution` is `none` (and `cut` and `metadata` without their measuring flags)
with `--dry-run` behind a fake `ffmpeg` that records any call, and asserts that no
call happened and no file appeared; the `analysis_only` tools in that test run with the real
ffmpeg and are checked for files only. Under `--dry-run` a tool prints the command lines
it would run, reports `dry_run: true`, and never reports an output probe. The
exceptions are stated per tool in the contract's `dry_run` field: `probe` and `check` are
read-only (ffprobe still runs; `probe` decodes with ffmpeg only with `--analyze`, to sample
picture levels); `sync`, `multicam`, `scenes`, `cropdetect`, `report`, `silence`,
`loudness` and `stabilize` still run their ffmpeg/ffprobe measurements (the analysis is the
tool's job; only the artifact is skipped, including side files such as `--edl`, `--sheet` or a
generated `.ass`), `overlay` measures the lines of a multi-line `--text` with one drawtext on a
generated frame on FFmpeg 8.0, 8.0.1 and 8.1.0 (it draws them one by one there), `metadata`
with `--auto-chapters` and `cut` with `--snap beats` decode the input for their measurement,
`render` and `batch` run each stage or step as its own dry run (a measuring stage measures an
input that exists), and `verify` does not support dry-run (its steps run, and its document says
`dry_run: false`). `tests/test_contract.py` runs the dry run of every tool that supports one
behind an ffmpeg that logs each decode and asserts that every tool that decoded is in
`DRY_RUN_ANALYSIS`. `SKILL.md`, `README.md`, `references/scripts.md` and `references/flags.md`
repeat the same list (a test checks each names every tool in it); the contract is the authority.
"No file" leaves out one file the user asked for: with `FFMPEG_SKILL_USAGE_LOG` set, a dry run
appends its line to the usage record like any run (see `contract-results.md`).

A dry run and a real run report the same missing filter or encoder. `render.py`, and `waveform.py`
with `--title`, `--srt` or `--text`, run their work as stages, and a stage finds a component the
build lacks only when it runs; so a real run of either first runs its own dry run (the same
command line with `--dry-run`) and, when that is refused with `filter_missing` or
`encoder_missing`, is refused with the same document (kind, message, `reason`, `details`, hint,
`stage`) before the first stage encodes. Any other outcome of that dry run is left to the real
run (#510).

`cut.py --dry-run` does not write the cut, so it does not know where a single stream copy lands:
a plan of `mode: copy` (or `smart`) names in `possible_reencode_reason` the `reencode_reason`
values a real run may still add, and a `notes` line says the same: `tolerance` when the copy is
judged by its written length (a copy that lands `--tolerance` or more from the requested cut is
re-encoded, `mode: hybrid`), `copy_failed` and `stream_lost` on every copy, `concat_fallback` on a
`--segments` copy join, `smart_fallback` for `--smart`. It is `[]` in a real run and for a plan
that already re-encodes. `batch.py --dry-run`'s `cut_stream_copy` counts those plans, and the calls
of a row a real run serves from the cache (`cached: true`, served by the dry run too) as the run that
stored it measured them; its summary line says the two apart (#540).

`--codec h264|hevc|av1|prores` and `--quality N` (1.8) are on every tool that re-encodes,
marked `common`. They are resolved in one place
(`_common.encoder_args()`): hevc keeps an HDR source Main10 with its tags and writes 8-bit
BT.709 for SDR; av1 is SVT-AV1 with libaom as the fallback; prores is 422 HQ and needs a
`.mov`/`.mkv` output; h264 refuses an HDR source (`kind: input`). `--quality` is the CRF scale;
its default is the tool's own (18, `proxy.py` 30). 1.x also accepted `--crf` as an alias; 2.0
removed it (`export.py` keeps its own `--crf`). Without `--codec` the encoder is what it always was (x264 for SDR, x265
Main10 for HDR), so the flags add no behaviour to a caller that does not pass them.
Every SDR line except prores is tagged BT.709; a source whose matrix is BT.601 (`smpte170m`,
`bt470bg`, or `fcc`/`smpte240m`) is converted to it in the filter graph (`colorspace`, matrix
only; `_common.bt709_matrix_filter()`), so the label and the pixels agree. An untagged or BT.709
source adds no filter, and the tags themselves never convert (`bt709_tag_args()`). An RGB picture
(a PNG or JPEG still, a PNG sequence, a qtrle clip, an `overlay --image` logo, an emoji PNG,
`waveform --image`) is converted to BT.709 YUV explicitly (`scale=out_color_matrix=bt709`; a JPEG is
a `bt470bg` source); `grid.py` converts each cell by its own tags. An RGB source that probes HDR
or BT.2020 keeps the 10-bit line, and its YUV is made with the matrix that line tags
(`scale=out_color_matrix=bt2020`, tagged `bt2020nc`; `_common.color.hdr_rgb_matrix_filter()`, #544);
an 8-bit BT.709 line given such a source (an `export.py` fixed preset, `grid.py`) and an alpha line
do not convert it. Where a converted picture meets an
untagged one in a mixing filter, the untagged one is labelled BT.709 (`setparams`, tags only), so
FFmpeg 7.1+'s colourspace negotiation converts neither (`join`, `multicam`, `broll` and `overlay --video`
too, beside a converted clip). A colour a tool draws from a hex or named value (a pad, `tpad` or
`rotate` fill, `drawtext` and libass text and boxes, a `graphics.py` box or bar, `background.py`'s
`color`/`gradients`, `waveform.py`'s plate and waves) lands in the same BT.709: from FFmpeg 7.1
an untagged picture is labelled for the drawing filters, before 7.1 the drawing runs on an RGB copy
and only the pixels it touched are taken from it (`_common.drawn_chain()`); a grey changes nothing.
`cut.py` re-encodes an SDR HEVC source as x265 8-bit BT.709 (the default since 3.0.0, `--keep-hevc`;
`--no-keep-hevc` uses x264 as 2.x did); an HDR or BT.2020 source keeps the Main10 line with its own
colour tags either way. The
encoder each value needs is listed under the tool's optional capabilities (`--codec hevc` and
so on). `export.py` refuses `--codec`: its presets decide the codec.

`--hw` / `--no-hw` are on the same tools and on `export.py`, marked `common`;
`render.py` and `batch.py` take them for every stage they run. They are two booleans in the
input schema (`hw`, `no_hw`; MCP sends `--hw` for `hw: true` and `--no-hw` for `no_hw: true`),
mutually exclusive. `--hw` moves an h264/hevc/prores encode to Apple VideoToolbox (Apple Silicon
only; AV1 stays on the CPU), and off macOS an SDR h264/hevc encode to NVIDIA NVENC when
`ffmpeg -encoders` lists `h264_nvenc`/`hevc_nvenc` (#694; otherwise it stays on the CPU with a note); `--no-hw` keeps it on the CPU even when `FFMPEG_SKILL_HW=1` makes the
GPU this machine's default. Neither changes anything for a caller that passes neither on a
machine without the variable, with one exception: on a build whose `ffmpeg -encoders` has no
`libx264` (or no `libx265`) but has the matching VideoToolbox encoder, on Apple Silicon, an H.264
(or HEVC) encode takes VideoToolbox without `--hw` -- `export.py`'s presets too, which
`FFMPEG_SKILL_HW` never moves -- because there is no CPU encoder to choose instead; `--no-hw` still
asks for the CPU and gets what ffmpeg says about it. What ran is in the result's `encoder` and `hw`
(see the keys added after 2.2.2 in `contract-json-keys.md`, and `doctor`'s
`gpu_encoders`/`covered_by` in `contract-delivery-capabilities.md`).

`FFMPEG_SKILL_ENCODE` (#576) holds a project's house encoder settings, comma-separated:
`codec=h264|hevc|av1|prores`, `quality=N`, `preset=<x264 preset>`, `hw=0|1`, and a bare `locked`
(`FFMPEG_SKILL_ENCODE=codec=h264,quality=18,preset=medium,locked`). A flag the call leaves out takes
the house value: `--codec`, `--quality`, an x264 `--preset`, and `--hw`/`--no-hw` as
`FFMPEG_SKILL_HW` would (so not on `export.py`'s delivery presets, which keep their own codec and
CRF; `render.py` passes no `--intermediate-preset` to its stages when a preset is pinned). Unlocked,
a flag the call gives still wins. With `locked`, a flag given with another value, and `--fast`
where a preset is pinned, is refused before ffmpeg runs, dry runs included (`kind: input`,
`error.reason: encode_policy`, `details: {key, asked, policy}`). An entry that does not read is
refused the same way (`details: {entry}`) by every tool the variable applies to: a house setting is
never skipped. Unset, nothing changes. `render.py`'s and `batch.py`'s cache keys include it when set.

`--plan FILE` (1.6) is a dry run that also writes a plan document: `{"plan_version": 1,
"tool", "argv", "cwd", "inputs": [{"path", "size", "sha256_head_tail"}], "commands",
"unbound_inputs", "output", "verify": [{"tool": "probe"}, {"tool": "check", "platform"}], "notes"}`. It
implies `--dry-run`, so the same execution rules apply; `inputs` covers the `-i` files of the
planned commands, existing file arguments and the media, text, JSON, subtitle, LUT or font
inputs the tool registers as it reads them. Both `--flag FILE` and `--flag=FILE` bind the same
registered input. `unbound_inputs` (absolute paths, additive to version 1)
names the inputs that did not exist yet when the plan was made (an earlier step's output), which
therefore carry no fingerprint. Tools that print their document without `--json`
(`probe`, the analysis tools) still write the plan at exit; `verify.py` and `render.py`
refuse `--plan` (their steps run for real; a project file is already a plan). `render.py FILE` executes a plan:
it refuses (`kind: input`, `error.reason: plan_inputs_changed`) when an input's size or head/tail
hash differs from the plan, with every input's `{path, status, expected, actual}` in
`error.details.inputs` (`actual` is `"missing"` for a file that is gone) beside `plan_sha256` and
`checked_at`, and appends one record to the audit log (`contract-results.md`); a wrong `plan_version`, an unknown
tool, a vanished `cwd` or a malformed `argv` is refused the same way under its own reason. It then
runs the tool with the planned `argv`, then the verify steps (a `check` step may also carry
`"content": true`, added by hand, for `check.py --content`), and reports `plan`, `plan_sha256`,
`tool`, `tool_result`, `check` and `unbound_inputs` (each one also a `diagnostics.warnings` entry:
nothing checked that file). `plan_version` is bumped when the execution document's shape changes.

With `fit.py --duration`, dry-run JSON, saved plans and completed results include a `timing`
object with `method`, `source_duration`, `target_duration`, `speed_factor` and `retimed`. Durations
are in seconds. The speed factor is the computed source/target ratio for `speed`, and 1 for
`trim`. `retimed` says whether the command includes a speed change. A ratio within 0.0001 of 1
leaves the speed unchanged. A dry run without a usable input length reports a null source
duration, factor and retime decision for `speed`. Saving a plan checks that its input still
matches the fingerprint taken before measuring it. Plan execution uses `argv` and measures
the output duration separately.

With `fit.py --fit crop` and a source whose size is known, dry-run JSON, saved plans and completed
results also include a `crop` object (#581): the window kept, `{x, y, width, height}` in the
source's displayed pixels (rounded), `source_width`, `source_height`, and `scaled` (`x`, `y`,
`width`, `height`, `frame_width`, `frame_height`: the offset and size in the scaled frame the crop
filter cuts from). It is computed from the numbers the crop filter is built from, not measured;
`picture`, after a real run, is the measurement. A dry run whose input is not there yet has none.

`silence.py --audition DIR` (#581) writes, per join between two kept ranges, a short clip of the
cut as it sounds there and `DIR/index.json` listing them; the result's `audition` is the same
document (`dir`, `index`, `seconds`, `height`, `count`, `cuts`). Each entry of `cuts` has
`cut_index`, `source_out`, `source_in`, `output_t` (the join's time in the cut), `clip`,
`clip_source` (the two source ranges joined), `join_at` (seconds into the clip) and `duration` and
`audio`, measured on the written clip (`null` under `--dry-run`). A clip holds at most
`--audition-seconds` (2 by default, 0.5..10) of each side, never more than that side's own range,
joined the way the cut is (no fade), at most 360 lines high and never enlarged, in the default
codec whatever `--codec` says, `.mp4` (`.m4a`
for a sound-only cut). A range removed at the file's start or end joins nothing and has no clip.
`DIR` must exist (`output_dir_missing`); an existing clip or index is `output_exists` without
`--overwrite`, and so is an existing `-o`, before the first clip. Under `--list` the clips are rendered and nothing else is; otherwise they are
written before the cut, which they do not need. `--max-cuts` bounds the number of clips, under `--list` too. A dry run
writes nothing. `--audition-seconds` without `--audition`, and
`--audition` with `--filler-list`, `--profile`, `--protect-ranges` or `--extract-profile`, are
refused.

With `fit.py --fit pad` or `--fit blur` and a source whose size is known, the same documents carry
`placed` (#581 part 2): where the picture lands in the frame, `{x, y, width, height, frame_width,
frame_height, scale, source_width, source_height}`, from the filters' own rules (scale rounds half
away from zero; pad floors the picture's size and offset to the chroma grid of the line written,
4:2:0, or 4:2:2 for `--codec prores`; the blur graph floors only the offset, to the source's grid).
`picture`, after a real run, is the measurement.

`cut.py --audition DIR [--audition-seconds S]` (#581 part 2) writes the same clips and index for the
joins of a `--segments`, `--remove` or `--word-segments` cut, but cut from the file the cut wrote,
after it: a stream copy joins where its keyframes landed (`source_in` is the keyframe, as in
`snapped_segments`) and a re-encode on the frame, so a clip is the join as it was made. The result's
`audition` adds `path` (the cut's `mode`), `made_from` (the output) and `commands` (the clips'
lines; the result's `commands` and `encoder` stay the cut's); `clip_source` is the range of the
written cut a clip holds. One range has no join and is refused, as is `--audition-seconds` without
`--audition`; `DIR` must exist (`output_dir_missing`), and every clip and the index are guarded
before the cut. A dry run plans the clips (`duration` null) and writes nothing.

`render.py` results, dry runs included, carry `clips` (#581 part 2): per project clip `{clip, src,
speed_factor, crop, placed}`. `speed_factor` is that clip's speed stage's (1.0 with none); in a dry
run whose clip is cut first it is computed from the planned length the stage's `--duration` is built
from. `crop` and `placed` are the fit stage's for a one-clip project (in a dry run whose fit input is
not written yet, from `fit.py`'s own dry run of the clip's picture, which the cut and the speed stage
keep); with several clips `join.py` frames each and they are `null`. The fit stage's `timing` is
passed on as `timing`.

`render.py --preview` (#581 part 2) renders the whole project at its own frame, every stage at the
`--fast` preset, so captions, graphics and overlays are laid out as the final's, then makes the
delivered picture small with `proxy.py` (the short side 540, never enlarged, quality 30) into
`<output>_preview.mp4` beside the output; the project's output is not written, the export (when the
project has one) writes into the work directory, the check stage is not run (`check_preview`), and
the result has `preview: true` and no `picture` (that was the full frame). It refuses `--stop-after`,
`--export-timeline`, `--write-project`, `--init`, `--list-templates`, `--compare-project` (it checks a
full-size render), a saved plan, a template pack and an audio-only output.

New `sequence` plans add a complete-file `sha256_full` fingerprint for each selected frame
in `inputs`. The additive `sequence_frames_sha256` field binds their order and contents.
The tool checks the same fingerprints again before saving the plan. Replay, including replay with
`--dry-run`, refuses a changed selection as `plan_inputs_changed`. For printf patterns the
selection ends at the first gap. Older plans without the field still run and warn
with `plan_sequence_unbound`; regenerate the plan to check the selection.

### Repeatability

No tool keeps state or uses randomness. `deterministic_inputs` is `false` only for
`verify` and `cropdetect`, whose output includes timings or machine state. `idempotency_hint` says what "same inputs"
gives you:

| Hint | Tools |
|---|---|
| `bit_exact` | probe, check, scenes, look, metadata, background |
| `content_equivalent` (same media, bytes may differ between encoder builds) | every encoding tool, cut, sync, report |
| `cached` | batch (content-hash cache, re-runs skip unchanged inputs); render **when `--cache DIR` is given** — the hint stays `content_equivalent` because that is what render is without the flag, and the cache is opt-in |
| `environment_dependent` | verify, cropdetect |

The hints describe the CPU encoders. Under `--hw`, or `FFMPEG_SKILL_HW=1` on the machine, a tool
that encodes video runs VideoToolbox or NVENC, whose bytes are not promised identical from run to run:
treat such a result as `content_equivalent` at best. That includes `background`, whose hint stays
`bit_exact` in the contract. The variable belongs to the machine, so the same flags can give x264 bytes
on one machine and GPU bytes on another; `encoder` in the result says which.

## `provides`

`provides` lists these 41 tools and the `crop` alias by a cross-repository Capability id, for
`kajisho5/AI-video-production-OS`'s `CapabilityContract.provides`
(`docs/SPEC.md` there), matching the ids already assigned to this Skill in
that project's own `docs/CAPABILITY_MATRIX.md` section 9 ("ffmpeg-skill's
21 raw tools ... are Capabilities in their own right, independent of the
higher-level Skills that delegate to them"): `[{"id": "ffmpeg-skill.<tool>",
"lifecycle": "EXPERIMENTAL", "tool_id": "ffmpeg-skill/<tool>"}, ...]`, one
entry per tool, sorted by id. The Capability id uses a dot
(`ffmpeg-skill.cut`) - the `<domain>.<verb>` shape every other Skill's
Capability ids use elsewhere in that project (`video.trim`, `audio.gain`,
...), with `ffmpeg-skill` as the domain - while `tool_id` carries this
contract's own slash-shaped `id` (`ffmpeg-skill/cut`) unchanged. It is
purely additive: derived from `public_tools()`, saying nothing `tools[]`
doesn't already say, only indexed by Capability id instead of tool name.

## `capability_map`

`provides` re-indexes each tool by an id shaped like the tool name
(`ffmpeg-skill.cut`); it doesn't tell a caller that "I need to trim a
video" resolves to `cut`. `capability_map` is the small, hand-authored
table that closes that gap: `[{"capability": "<domain>.<verb>", "tool_id":
"ffmpeg-skill/<tool>", "params": {...}}, ...]`. A planner that only knows
an abstract goal (`video.trim`, `audio.loudness`, `subtitle.burn`,
`media.stream.inspect`, `media.frames.extract`, `media.proxy`) looks it up here to find
the tool, then builds and runs that tool's own call from its
`input_schema` exactly as it would have if it already knew the tool name -
`capability_map` never executes anything itself, and this skill never
picks a capability on the caller's behalf.

Some entries also fix one or more `params` where the capability names a
*specific* behaviour narrower than the whole tool: `video.reframe` maps
to `fit` with `params: {"fit": "crop"}`, because `fit.py` also does
duration-fit and letterbox padding, and only the crop mode is a
"reframe". A caller resolving `video.reframe` should treat those params
as fixed inputs to that tool's own schema, not as optional defaults.

This list is deliberately short and will stay short: a capability is only
added when resolving it is a mechanical, no-judgment lookup. There is no
`video.highlight` entry, for instance, because `scenes.py --highlights`
ranks candidates by a measured proxy (audio energy or duration), never by
understood content - offering it as a blindly-delegable capability would
misrepresent what it does (see SKILL.md, "What this skill does and does
not decide"). `media.proxy` (a low-bitrate, fast-decode proxy for
downstream analysis/preview, distinct from `export.py`'s delivery
presets) resolves to `proxy` - itself a mechanical resize + re-encode
with no opinion on which asset should be proxied or what for.

