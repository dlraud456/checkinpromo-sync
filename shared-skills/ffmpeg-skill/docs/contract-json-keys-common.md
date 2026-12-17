# ffmpeg-skill contract: JSON keys — common verification and encoding

Detail file for `contract-json-keys.md`. Open it when a caller reads one of these keys: Cross-tool result keys: verification co-reporting (`property`/`expected`/`measured`/`provenance`, `attribution`, `unverified`), `encode`/`preview`, `encoder`/`hw`, the shared true-peak tolerance, and classified ffmpeg failures.

Keys are additive by release unless a row says otherwise; historical meanings are kept where a caller may still meet them.

## Added after 2.2.2 (all additive)

| key | tool | what it holds |
|---|---|---|
| `encode`, `preview` (#576) | every re-encoding tool, `export.py`, `render.py`, `batch.py`'s rows | `encode`: the settings the last video encode ran with, read off its command line as `encoder` is (absent when nothing encoded video): `{codec, crf, preset, hw, policy}`, `crf` and `preset` `null` where the encoder takes none (ProRes, VideoToolbox, whose `-q:v` is in `commands`), `policy` `{locked, applied}` (the keys `FFMPEG_SKILL_ENCODE` set for this tool's own flags, the call not giving them) or `null` when the variable is unset. Two runs whose `encode` differs drifted. `preview: true` when `--fast` made the output a preview (absent otherwise): it is not a final |
| `encoder`, `hw`, `notes` | every re-encoding tool, `export.py`, `render.py`, `batch.py` (and its rows), `waveform.py` | `encoder`: the video encoder the last command ran (after any GPU→CPU fallback; under `--dry-run`, the planned one), `copy` for a stream copy; absent when no command encoded video. A tool that runs other tools reports its stages': `render.py` its stages and an executed plan's tool, `waveform.py` the title/caption stage that writes its file (its `commands` include that stage's). `hw` is present when the GPU (VideoToolbox; NVENC off macOS) was asked for (`--hw`, `FFMPEG_SKILL_HW=1`, or a stage or `batch.py` item that reported it), on `export.py` when `FFMPEG_SKILL_HW=1` is set but its delivery preset does not take it, and when an encode ran on VideoToolbox because the build has no `libx264`/`libx265`: `{requested, source: flag\|env\|auto, used, fallback, notes}`. `requested` says whether this run's encodes were asked onto VideoToolbox (`false` for that export, and for `source: "auto"`, where nobody asked: `notes` names the missing CPU encoder and the one that ran, and `--no-hw` is not offered as a remedy since there is no CPU encoder to go back to; a job VideoToolbox refuses there is a plain `kind: ffmpeg` failure, not retried), `used` whether the encoder that ran last is a GPU one, VideoToolbox or NVENC (`null` under `--dry-run`, which ran nothing, and when the tool encoded nothing itself: `batch.py`, whose top-level `hw` gathers its items' `requested`/`source`/`fallback`/`notes` while each `results` row carries the item's own `encoder`, and `hw`/`notes` when VideoToolbox was asked for), `fallback` whether a job VideoToolbox refused was re-encoded on the CPU, and `notes` why. Only a VideoToolbox failure (the encoder could not open, or its compression session failed) is retried on the CPU; any other failure is reported as it happened, once. Every VideoToolbox encode adds a top-level `notes` line: its quality is not CRF-equivalent (`--quality` / a preset's CRF maps to `-q:v` approximately), and `verified` stays what it is for every tool, the measured properties of the output. A `kind: ffmpeg` failure under `--hw` / `FFMPEG_SKILL_HW` carries `encoder` and `hw` for the command that ran last (a stage's, when `render.py`/`waveform.py` re-raise it); when the command itself failed inside the run (not a tool's own check afterwards, such as `cut.py`'s), its message also names that encoder |

## Added in 2.18 (all additive)

These make a result carry what the VDC paper (Verification-Driven Coding) calls the co-reported
items: what was measured against what, how far, from where the expected value came, and what was
not measured. The 2.20 additions came from the same paper's baseline experiment — each was a length
or a silence a tool reported as fine while another measurement disagreed — and are documented with
their tools in the other detail files.

| key | tool | what it holds |
|---|---|---|
| `verification[].property`, `expected`, `measured`, `delta`, `tolerance`, `provenance` | steps that measure a property (join's `duration`, loudness's `loudness`, export's `loudness`, every `streams` step) | the property measured, its expected and measured values, their difference, the tolerance applied, and where the expected value came from: `specification` (the platform table), `user_specified` (a flag), `independent_measurement`, or `input_premeasurement` (the input's own probe) |
| `verification[].attribution` | any step with `ok: false` | `unresolved` until a tool knows whether the artifact, the reference, the measuring instrument or the expected value's provenance is at fault. A caller does not re-run on an unresolved failure: a re-run can hide which one it was |
| `unverified` | every writing tool `UNVERIFIED` names (`_common/emit.py`) | the output's properties this tool did not measure, e.g. `caption`'s `rendered_placement`, `sync`'s `lip_sync`. `verified` is about the measured properties only; a report that passes the verdict on must pass this list with it. The contract carries the same list per tool as `unverified_properties` |
| loudness `tolerance.tp` | `loudness.py`, `export.py`, and `check.py`'s true-peak row | the one dBTP margin every tool applies (`_platforms.TP_TOLERANCE_DB`, 0.1 dB); before 2.18 it was 0.1, 0.05 and 0.0 in the three tools |

## Classified ffmpeg failures (since 3.1.0; pre-flight check after 3.8.4)

An ffmpeg run that fails keeps `kind: ffmpeg` and exit code 1, and since 3.1.0 carries
`error.reason` and a `hint` when ffmpeg's own message names a cause a caller can act on
(`_common.runner.FFMPEG_FAILURE_CLASSES`): `disk_full` ("No space left on device"),
`encoder_missing` and `filter_missing` (`details.name`; the build lacks it, `doctor` says how to
get one that has it), `input_incomplete` ("moov atom not found", "File ended prematurely", or
MOV/MP4's offset-specific "partial file", even with exit 0; missing media cannot be rebuilt)
and `input_unreadable`. Explicit copy repair still measures damage without this refusal and
writes the available part for editing if the input's index survives.
After 3.8.4 an ffmpeg
command a tool runs through `run()` that names an encoder (`-c:v`/`-c:a`/`-c:s` and their
spellings, after the last input, for a stream kind the output keeps: not one `-an`/`-vn`/`-sn`
drops or no input file carries) or a filter (`-vf`, `-af`, `-filter:v`, `-filter:a`,
`-filter_complex`, `-lavfi`) the build's own list lacks is refused with that same `kind`, `reason`
and `details.name` before ffmpeg runs, under `--dry-run` too
(`_common.runner._check_build_components()`). Not checked: a measurement pass run through
`run_analysis()` (`loudness.measure()` and its loudnorm filter, for one: a pass that reports its
own failure carries ffmpeg's `reason` after the run, `ffmpeg_failure_extra()`), a VideoToolbox or NVENC encoder,
a `-filter_complex_script` or lavfi input, an explicit `-map` selection, and any command when the
list could not be read (that refuses nothing). A tool that copies the
source's subtitle and data streams retried the whole encode without them after any failure; it
now retries only when the source has such a stream and the failure is none of these.
