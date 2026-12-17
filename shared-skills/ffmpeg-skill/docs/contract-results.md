# ffmpeg-skill contract: invocation, success, failure and diagnostics

Detail file for `contract.md`. Open it for structured-argument mapping and path confinement, the exact success/failure documents, refusal `error.reason` catalogue, timeout/interrupted handling, `source_carry`, `diagnostics`, the audit log and the opt-in usage record.

## Invocation

Structured arguments are the canonical way to call a tool, on the CLI or through MCP.
The mapping is stated in `invocation.structured.argument_mapping`: positionals in
`input_schema.positional` order, `key` → `--key` with `_` → `-`, booleans as bare flags,
arrays repeated, `output` → `-o`, `loudness.lufs` → `-I`. `--json` is appended for every
tool except `probe` (JSON by default) and `look`.

A value is always a value. One that starts with `-` is passed as a single `--long-flag=value`
token (`{"text": "-50%"}` → `--text=-50%`, `{"lufs": -16}` → `--lufs=-16`), because argparse
reads a separate token that starts with `-` as the next option. When any positional starts with
`-`, every positional follows `--` after all the options, so `{"inputs": ["--plan=x"]}` names a
file called `--plan=x` instead of setting `--plan`. `render.py` builds its stage commands the
same way (`_common.option_args`), so an overlay or a title that starts with `-` works in a
project too.

The MCP server also accepts `{"argv": [...]}` for CLI compatibility. That path is
marked `canonical: false`: it is still bound to the named script and never reaches a
shell, but an agent ecosystem should use the structured form. No tool, CLI or MCP,
runs a shell, evaluates strings, or executes anything other than the named script,
`ffmpeg` and `ffprobe`.

Every input of every `ffmpeg` and `ffprobe` command a tool runs carries
`-protocol_whitelist file` (#572), so a file a demuxer finds named inside another file is opened
as a local file or not at all; `commands` shows it. `FFMPEG_SKILL_ROOTS` (unset by default) names
the directories a run may use, separated by `os.pathsep` (`:`, `;` on Windows), each absolute:
when it is set, an input or an output that does not resolve under one of them, symlinks
followed, is refused before ffmpeg runs, dry runs included (`kind: input`,
`error.reason: path_outside_roots`, details `{path, resolved, roots, ignored}`; an entry that is
not absolute allows nothing and is listed in `ignored`). It covers the inputs and the output of
every ffmpeg/ffprobe command, every file a tool writes itself (side files, `--plan`), the text
and JSON files it reads (projects, recipes, brands, subtitles), `color.py --lut`, and
`render.py --work`/`--cache`/`--audit-log` and `batch.py`'s `output_dir`/`--work`. The system
temp directory is always allowed, because the tools keep their intermediates there, and so is
reading the skill's own `templates/`; a font is not checked. `verify.py` reports a step refused
this way as that step's failure (`kind: verification`), as it does any step's.


## Success, failure and diagnostics

Success (`exit 0`): one document matching `output_schema`, always with
`status: "completed"`, `output`, `dry_run`, `commands`, and `probe` of the output when a
file was written. `probe` prints its measurement document directly.

Every writing tool also reports what it verified itself (1.7): `verification` lists the
steps (`{"step": "probe", "ok": true}`; `loudness` with the measured and target values for
`loudness.py` and the platform presets of `export.py`; `check` with the platform for
`render.py`; `color_tags` with the tags ffprobe read back for `color.py --retag`, which fails
with `kind: verification` when they are not the requested ones), and `verified` is `true` only when the artifact was written, probed and every
listed step met its target. A `--dry-run` document has `verified: false` and an empty list.
`export.py` whose written file misses the platform's loudness spec stays `completed` (the
file is valid) with `verified: false` and the fix in `notes`, so a caller keys on one field.

Success is decided by `verify_output` in `_common` (`scripts/_common/probe.py`), not by the
ffmpeg exit code alone:
the file must exist, be non-empty and give ffprobe at least one stream. A tool that ran
ffmpeg successfully but has no usable artifact fails with `kind: output` (a 0-byte file is
removed so a later step cannot mistake it for a result).

Failure (non-zero exit; 127 when ffmpeg/ffprobe is missing): the message on stderr as
before, and, when `--json` was given, on stdout:

```json
{"status": "failed", "exit_code": 1,
 "error": {"kind": "input | ffmpeg | output | missing_tool | timeout | verification | interrupted", "message": "...",
           "code": "INPUT_INVALID | DEPENDENCY_MISSING | FFMPEG_EXECUTION_FAILED | OUTPUT_INVALID | TIMEOUT | VERIFICATION_FAILED | INTERRUPTED | INTERNAL_ERROR",
           "retryable": false,
           "hint": "optional: what to change", "reason": "optional, on a refusal: a code from error_reasons",
           "details": {"path": "optional, with reason: the facts the message is written from"}},
 "commands": ["ffmpeg ..."]}
```

`message` carries the script's own reason (missing input, ffprobe failure, the last
stderr lines of ffmpeg, the verification that failed); an optional `error.hint` names the
flag change that would make a retry meaningful (never a diagnosis of the media); `commands` lists what was planned
or run so the caller can retry or report without re-deriving the command (a line that names a file
the tool wrote for the run and removed when it exited, such as a concat list, is a record of it); `kind: ffmpeg`
failures add `ffmpeg_returncode` (ffmpeg's own exit code; the process exits 1). `code` is a
purely additive, statically-mapped relabelling of `kind` (never a new distinction `kind`
doesn't already make) for a caller that wants a stable enum instead of matching `kind`
strings. `retryable` is currently always `false`: none of the kinds are distinguishable
today from a deterministic failure that would fail identically on a blind retry, so nothing
here claims otherwise until real exit-code/stderr sniffing exists to back that up.

For single-file video delivery presets other than GIF, `export.py` exits nonzero if an
expected A/V stream is missing or the expected video codec (for an editing master also its
profile and pixel format), enabled preset dimensions, fixed
preset fps, preset duration cap or `--max-mb` limit fails verification. The JSON result reports
`kind: verification`, `verified: false`, the retained file and the failed steps. Plain mode
reports the error on stderr. A failed loudness step is advisory for export and sets
`verified: false` in JSON. Dry runs finish without post-export assertions.

What a post-export check does when the written file does not match the request (#620), by
property. A check fails (`verified: false`; `export.py` and `join.py --copy` also exit 1 with
`kind: verification`, the file kept) when the property is one the caller named or the tool planned
and it can state: the streams present, the video codec, a fixed frame rate, the frame size, a
duration cap or `--max-mb`, a copy's length against the span its keyframes allow. It warns (a
`notes` line or a `diagnostics.warnings` code, `verified` unchanged) when the file is what was
planned but not what was asked: a copy's in or out moved more than 0.25 s from the request
(`copy_drift_large`). A loudness miss is the one advisory step that still sets `verified: false`
(`export.py`, exit 0).

| Tool and mode | Duration is judged against | A miss |
|---|---|---|
| `cut.py` stream copy, one range or `--segments`/`--remove` of video | the sum of the keyframe-derived spans (`snapped_segments`), one frame plus the source's reorder depth per part (`copy_span`); a `--segments` total is also held to the request within `--tolerance` (`cut_total_duration`) | `verified: false`, exit 0, file kept (the file is valid and `--accurate` is named); a single copy past `--tolerance` of the request is still re-encoded before it is judged |
| `cut.py` audio-only `--segments` copy | the requested length, within `--tolerance` (`cut_total_duration` only) | `verified: false`, exit 0, note |
| `join.py --copy` | the clips' summed lengths, `0.05 s` per clip plus one frame, and every video packet counted | exit 1, `kind: verification`, `error.hint` drops `--copy` |
| `export.py --preset copy` | the preset's own maximum only (a copy has no `--start`; `--duration S` ends on a packet at or after S and is not judged) | exit 1 only for a missing stream, codec or cap |

`fit.py --duration` refuses an implicit speed factor above 1.15 or below 1/1.15
with `error.reason: fit_method_required`. Choose `--method speed` to retime or
`--method trim` to trim. For stretching, `--smooth blend` and `--smooth interpolate`
also express a choice to retime. A large retime that proceeds reports
`large_speed_change` in `diagnostics.warnings`. The warning and refusal details
carry `factor`, `threshold`, `source_duration` and `target_duration` (seconds).
These rules also apply to dry runs with a known source duration. A pending source
is checked when its duration can be read.

A refusal also carries `error.reason`, a stable snake_case code for *why*
(`contract --json` → `json_output.error_reasons` lists them: `output_exists`, `output_is_input`,
`output_is_directory`, `output_dir_missing`, `output_dir_not_writable`, `output_locked`,
`output_container_codecs` (a `.webm` or `.mxf` output for an H.264/HEVC or AAC encode, which those containers cannot hold, an `.mpg`/`.mpeg` output for an AAC encode, which MPEG-PS cannot hold, an `.avi`, `.wmv` or `.asf` output for an H.264/HEVC encode or a stream copy of B-frame video, whose presentation times they do not store, or an `.flv` one, where a seek to the start of B-frame video fails),
`media_path_is_url` (`subfile,...:` included), `media_path_is_playlist` (an HLS, DASH, IMF or ffconcat playlist given as media, DASH and IMF told by content whatever the file is called), `media_path_has_line_break` (a path with a line break, which a concat list cannot hold), `path_outside_roots` (an input or output outside the directories `FFMPEG_SKILL_ROOTS` names, see [Invocation](#invocation)),
`output_looks_like_option` (an output starting with `-`, other than `-` for stdout), `output_extension_missing` (a media output with no file extension, which leaves ffmpeg no container to choose), `output_extension_unknown` (a media output whose extension this ffmpeg build maps to no muxer, such as `out.xyz`, with no `-f`), `output_extension_unsupported` (a `.wma` output the run would encode into; `.wma` is written only as a stream copy of WMA sound), `output_extension_audio_only` (an audio-only extension such as `.wav` or `.m4a` for a run that writes a picture), `output_path_taken` (two files one run writes share a path), `media_path_not_a_file` (a FIFO or device as input), `input_is_directory`, `input_empty` (0 bytes), `input_not_media` (ffprobe cannot read it as media) and `input_permission_denied` (the file, or a directory on the way to it, is not readable by the user; a path that is not there stays "input not found"), `still_unreadable` (a file with an image name that ffmpeg cannot decode as one; for `sequence.py`, a frame of the sequence that does not decode, when its decode check completes; when the check cannot be made a note says so and the encode runs), `silence.py --timemap`'s `timemap_path_taken`, `join.py --copy`'s `join_copy_mismatch`,
`render.py`'s `plan_*` reasons, `--codec av1`/`prores`'s `encoder_missing` and
`encoder_list_unreadable`, and `--transcribe`'s `asr_engine_missing`, `no_speech`, `engine_failed`
and `english_only`), and `error.details`, the facts the message is written from, so a
caller never parses the prose:

```
"error": {"kind": "input", "message": "refusing to overwrite existing output 'out.mp4': ...",
          "code": "INPUT_INVALID", "retryable": false, "hint": "pass --overwrite, or choose another -o path",
          "reason": "output_exists",
          "details": {"outputs": [{"path": "out.mp4", "resolved": "/abs/out.mp4", "size": 48213, "mtime_ns": 1729660000000000000}]}}
```

A tool that runs another (`render.py` stages and plans) forwards the child's `reason` and
`details` in its own `error`. Both are absent on a failure that is not a refusal, like `hint`.

A `timeout` or `interrupted` failure exits 124, or 130/143, whether the tool or a child tool it ran
was stopped (`export.py --normalize`'s loudness pass, `render.py`'s stages, check, executed plan and
pack destinations, `waveform.py`'s title and captions pass the child's code on). Its message ends "nothing was written" only when
that is so: once a tool has written its deliverable and runs a further step on it
(`export.py --normalize`, `render.py`'s chapters and check stages), the message names the file,
says it is kept without the step that was stopped, and the document carries it as `output`
(3.1.6, #415).

**Source carry-over.** Every tool that writes a media file compares what its first input carried
besides the picture and the sound with the file it wrote, and says so in `source_carry:
{kept: [...], dropped: [...]}`. The items are `subtitles`, `chapters`, `cover_art`,
`audio_channels` (a surround source only: more than two), `attachments` (Matroska attached files,
such as the fonts of a subtitle track; only a Matroska output holds them), `video_streams` (a
source with more than one playable picture: the tools write one), `creation_time`,
`audio_language` and `timecode`. A timecode is compared by its value: it is kept when the written start timecode
labels the frame the output starts on, which is the source's own label or, where the tool moved
the picture's start (`cut` from a later frame, `fit --method trim`, `sync --trim-second`, a
`render.py` clip with an `in`), the label of the source frame the output now starts on. A join of
several ranges (`cut --segments`, `--remove` leaving two or more) writes no start timecode, since
no single start labels the frames after the first join. The key is present only when the source
had at least one of them, so a result for a plain source is unchanged. It is absent under `--dry-run`, for a still or GIF output, and when two
or more inputs have a picture or sound (which one's items the output should carry is the tool's
choice). `render.py`, whose stages run as their own tools, compares a project whose clips are all
one file, with no music, replacement or effects track and no video layer, with that file; its
timecode counts as kept when every stage that compared it kept it. An item bound to a stream the output does not have at all is not compared (a sound-only
extract has no subtitle track to lose). It is a report, not a check: `verified` does not depend on
it. A dropped `subtitles`, `chapters`, `cover_art`, `audio_channels`, `attachments` or
`video_streams` also records one
`source_items_dropped` warning and a notes line; a subtitle track the tool already reports through
`dropped_non_av_streams` is not warned about twice, and a lost tag is listed without a warning.

**Diagnostics.** What a run decided on its own -- a warning, a fallback it took, a step it
skipped -- is recorded as it happens (a stderr line too) and lands in the document as
`diagnostics: {warnings, fallbacks, skipped}`, each entry `{code, message, ...facts}`; it is
present on success and failure documents alike, only when one list is not empty, and an entry a
`render.py` stage reported carries `stage`. `contract --json` → `json_output.diagnostic_codes`
lists every code with its bucket and meaning (a test reads every `warn()`/`record_fallback()`/
`record_skip()` call against it). Among them: the runner's `odd_dimensions_scaled_even` (an encode
re-run with an even scale, or broll.py's odd-sized A-roll scaled even up front; the frame loses a
row or column), `non_av_streams_dropped` (with the
failed attempt's error and `dropped`, the stream types the retry leaves out, beside `dropped_non_av_streams`), `measurement_input_pending` (skipped: a
dry-run measurement of an earlier stage's output), `ffmpeg_list_unreadable` (`ffmpeg -encoders` or
`-bsfs` could not be read; what needed it names the read failure, not a missing encoder) and
`timeout_env_invalid` (an `FFMPEG_SKILL_TIMEOUT` that is not a number, read as the 1800 s default, or is
negative or above 500000 s, read as 0, no limit; a negative or too-long `--timeout` is refused instead, `kind: input`);
`av1_encoder_libaom` and `crf_clamped`; `font_substituted` (with `font_used`); `drift_correction_skipped`
(with `drift_skipped_reason`); `cropdetect_windows_failed` (with `windows_failed`);
`ass_lines_unshifted` / `ass_lines_malformed`; `timeline_parse_failed`; and every `warning:` line a
tool used to print to stderr only (emoji fallbacks, silent or short inputs, memory-heavy jobs,
`--strip-dovi` without Dolby Vision, `render.py`'s frame-from-preset and `--normalize` defaults).
`render.py`'s plan, check and cache records (`check_dry_run`, `check_output_unparsed`, `cache_entry_damaged`, ...),
`export.py`'s `loudness_not_measured`, `loudness_outside_spec`, `colour_not_converted`, `size_over_limit` and `repair_incomplete`, `export.py` and `fit.py`'s `picture_small_in_frame`, `color.py`'s `legalize_residual`, `multicam.py`'s
`camera_not_started`, `report.py`'s `report_section_missing` and `batch.py`'s cache records
(`batch_cache_reset`, `batch_cache_output_changed`, ...) are listed there too. Every one of them
still prints its stderr line; the record is additive.

**A result that is not the one asked for says so.** `verified` is the conjunction of every
`verification` step, and a tool that runs others counts theirs: `render.py` lists each stage's own
steps beyond its intermediate's probe, tagged with `stage` (a cached stage's as the cache recorded
them), and its `notes` carry each stage's notes prefixed with the stage's tool, so an export that
missed its platform loudness leaves the render `verified: false`. A step that could not be
measured is a failing step with a `reason`, never an absent one: `export.py`'s unreadable loudness
is `{step: loudness, ok: false, reason: not_measured}` with `loudness.measured: false`, and
`report.py` lists each section it built (`loudness`, `compliance` with `passed`,
`contact_sheet`), one it could not with `ok: false` and the child's `reason`/`message`. A
deliberate change of result is a field: `export.py`'s `trimmed: {from, to}` when a platform
maximum cut the clip, `multicam.py`'s `cuts` naming the camera rendered (camera 0 where the one
asked for had not started, with a `camera_not_started` fallback). `batch.py` keeps `ok` as "every
step completed" (a spec miss is `completed` + `verified: false`, not a failure) and adds `verified`
and `unverified: [{step, tool, failed}]` to each row, one `item` verification step per row, a
failed row's `error: {step, tool, kind, message, code, reason, details, hint, exit_code}` from the
failing step's own document, and `cache_miss` when a cache entry was not served because its output
changed or could not be checked; an interrupted batch has a row for every input
(`interrupted: true`, or `skipped: "interrupted"` when it had not started) and `total` counts them
all; under `--watch` a source that has not settled since the previous poll is `skipped: "settling"`
(`ok: false`, not cached) and processed on a later pass. `verify.py`'s steps keep the tool's `kind`, `reason`, `message` and `exit_code`, and the steps
that do not apply are listed under each file's `skipped` with a reason.

**Audit log.** Events a later reader must be able to reconstruct are appended as JSON lines,
`{ts, tool, event, pid, plan_sha256, details}` (`plan_sha256` on plan events): `plan_rejected`,
`lock_takeover`, `output_unlocked`, `output_is_input_refused` when a log was named,
`cache_entry_damaged` (`render.py --cache`) and `batch_cache_reset`. The file
is `render.py --audit-log FILE` when given; otherwise a refused plan's `<plan>.audit.jsonl` next
to the plan, a lock event's hidden `.<output>.ffskill-audit.jsonl` beside the output, and a cache
event's `.ffskill-audit.jsonl` in the cache directory or the batch's `output_dir`. Nothing
is appended under `--dry-run`. A record that cannot be written is a `diagnostics.warnings` entry
(`audit_log_unwritable`) and never fails or blocks the run; the refusal's `details.audit_log`
says `{path, written}` either way.

**Usage record (#689).** A separate, local, opt-in record of how the tools are used
(`execution.usage_record`). `FFMPEG_SKILL_USAGE_LOG` unset, empty or `0` (the default) writes
nothing anywhere; `1` appends to `ffmpeg-skill/usage.jsonl` under `$XDG_STATE_HOME` (default
`~/.local/state`; `%LOCALAPPDATA%` on Windows); an absolute path appends to that file. Every run of
every tool appends one JSON line at exit, dry runs, refusals and argument errors included, with
exactly `{tool, version, status, kind, reason, flags, seconds, ffmpeg_major}`: `status` is
`completed` or `failed`, `kind` and `reason` are the failure's `error.kind` and `error.reason`
(`kind: usage` for a command line argparse refused, `internal` for a traceback), `flags` the option
names given as the tool defines them (an abbreviation as the option it stands for, an unknown
option left out), sorted, and `ffmpeg_major` the FFmpeg major the run read (`null` when it read
none). No value, positional, path, file name or text is ever in it. A log path that is not
absolute, is outside `FFMPEG_SKILL_ROOTS` when that is set, is a path the command line names, or
is not a regular file is judged before the run and not written: a `diagnostics.warnings` entry
(`usage_record_refused`, `why` the code). An append that fails at exit, or a log that turns out to
be a file the run read or wrote, is one stderr line starting `usage record:`, since the document
is already printed. Either way the run's document and exit code are unchanged. `python3 scripts/_contract.py doctor --usage` prints the counts as JSON (the file's
path on stderr only). Nothing is sent anywhere. The audit log above is a different file and is
unchanged.

