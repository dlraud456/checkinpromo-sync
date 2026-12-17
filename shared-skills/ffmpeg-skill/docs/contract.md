# ffmpeg-skill execution contract

`ffmpeg-skill contract --json` (or `python3 scripts/_contract.py --json`) prints
the machine-readable contract: which tools exist, what each needs, takes and
writes, how results are verified, and what to assume about dry-run, input
preservation and repeatability. Planning agents consume it instead of `SKILL.md`
(written for a coding agent working by hand).

It is about 950 KB, almost all `tools`: 41 tools plus the `crop` alias.
`--tool NAME` (repeatable) keeps only the named tools (55–85 KB for one);
unknown names are refused (exit 2, with the list); `doctor` takes no such flag.

The contract is derived from the code that runs: the tool list is every script in
`scripts/` not starting with `_`; each `input_schema` is generated from the
script's `argparse` parser when printed; facts a parser cannot express (role,
required components, verification/visual-check policy) live in one table in
`scripts/_contract.py`, checked against the scripts, MCP server and installer by
`tests/test_contract.py`. The prose tool count here, in README, `SKILL.md` and
`package.json` is likewise test-checked against `scripts/`.

Exhaustive detail is in the files listed at the end.

## Versions and the 4.x stability guarantee

`contract_version` (`2.0`) is the document shape — renamed/removed/redefined
keys or a ToolSpec shape change bump it. `skill.version` (`4.40.16`) is the
package version, changed every release; adding a tool/flag keeps
`contract_version`. Pin both (skill by npm version or git tag, not `main`).

4.x splits the promise by each tool's `stability` in `contract --json`:

- **`stable`**: the 12 core tools (`render`, `look`, `caption`, `export`, `check`, `fit`, `cut`,
  `audio`, `loudness`, `graphics`, `silence`, `probe`; the MCP server's default `tools/list`).
- **`beta`**: the other 29 (and the `crop` alias). An argument or output key may be
  removed, renamed or made required in a minor release after one minor release
  listed in `deprecated`. Tool/script names are not removed in 4.x; a beta tool
  may become stable in a minor, a stable one never becomes beta before 5.0.

For stable tools throughout 4.x: ids/scripts never removed or renamed; CLI
arguments never removed, renamed or made newly required (new optional ones may
be added); `--json`/`contract --json`/`doctor --json` keys never removed or
retyped (new keys may be added); exit codes unchanged (0 success, 1 failure
including ffmpeg, 2 unknown/undecidable in `doctor`, 124 timeout, 127 missing
tool, 128+signal interrupted); MCP names/schema follow; behaviour for the same
input/arguments changes only for a defect or an FFmpeg change, with a CHANGELOG
line. One owner-decided exception (2026-11-27, #681): `join.py` (beta) now joins
end to end with no `--transition` (was 0.5 s `fade`; `--transition fade` restores
it, `--duration` alone is refused); `render.py` keeps its 0.5 s fade default.

Not covered: `--help` wording, descriptions, stderr, `details`/`notes` free
text, `scripts/_*.py` internals, evals, `.claude/` skills. A snapshot test pins
argument names/requiredness against `tests/fixtures/mcp_tools.json`
(regenerate: `UPDATE_MCP_SNAPSHOT=1 python3 tests/test_contract.py`).

Deprecation: announce in a minor (old form works, stderr warning, CHANGELOG,
`--help` mark), keep ≥2 minors or 90 days (beta arguments: one minor), remove
only in the next major under "Removed". Behaviour-changing defect fixes ship in
a patch with a CHANGELOG line instead. Top-level `deprecated`/`removed` list
`{what, since, replacement, removed_in, where}`. Currently deprecated: **Python
3.10** (since 4.38.0, removed in 5.0.0) — it works through 4.x; `doctor` and the
installer warn to use 3.11+.

Floors: Python `>=3.10` (stdlib only), FFmpeg/ffprobe `>=6.1`, Node `>=16`
(installer only). Tools refuse a readable ffmpeg/ffprobe older than 6.1
(`missing_tool`/`ffmpeg_unsupported`; unreadable git/vendor versions pass);
`doctor` lists unsupported floors with `ok: false`. Migration tables:
`contract-history.md`.

## Skill and ToolSpec

ffmpeg-skill is a local execution skill: it measures, transforms and verifies
media with local FFmpeg, and provides no AI reasoning, decisions, production
plans, project IR, approvals, network access or transcription engine.
`execution`: `shell`/`arbitrary_executables`/`network`/`input_mutation` all
`false`, plus per-engine `model_downloads` (its own code opens no connection,
but faster-whisper's first model fetch runs in its process).

One ToolSpec per tool under `tools`, sorted by id (`ffmpeg-skill/cut`, …), with
`id`/`name`/`version`/`executable`, `examples[]` (parsed from SKILL.md's request
table or `references/requests.md`), `role`, `capabilities.required`/`optional[]`,
`inputs`/`outputs`, `input_schema`, `output_schema`, `supports_dry_run`/`dry_run`,
`supports_json`, `supports_json_brief` (compact `summary` for `probe`, `commands`
as a count, passing verification steps dropped), `mutates_input` (always
`false`), `stability`, `produces_artifact`, `verification`,
`requires_visual_verification`, `unverified_properties`, `reencodes_video`/
`reencodes_audio` (`always`/`never`/`conditional` when that stream is present;
conditional tools carry `reencode_note`, and several visual tools re-encode audio
too because `-c:v` re-encode is never mixed with `-c:a copy`), `audio_only`/
`video_required`, `deterministic_inputs`/`idempotency_hint`, `mcp`, and
`alias_of` on an alias only. Exact semantics: `contract-tools.md`.

### Aliases

A folded tool keeps its script, CLI, MCP name and schema, is marked `alias_of`,
and is excluded from the count, SKILL.md/README tables and `tools/list`;
`tools/call` still runs it. The one alias is `crop` (= `fit.py --rect W:H:X:Y`);
both treat a box without `--x/--y` as centred.

### Roles and verification

Every tool is in exactly one row; a parenthesis after a name is a note, not part
of it. The workflow is "probe first, verify last", stated per tool:

| Role | Tools |
|---|---|
| `analysis` (measures, writes no media) | cropdetect, probe, scenes (`--sheet` draws a contact sheet PNG, `--edl` writes a text list) |
| `analysis_and_execution` (measures by default or with a flag, can also write) | loudness (`--measure-only`), silence (`--list`), sync (offset JSON without `-o`) |
| `execution` (writes a new artifact) | audio, background, batch, broll, caption, color, crop, cut, deinterlace, denoise, export, fit, freeze, graphics, grid, insert, join, loop, metadata, multicam, overlay, pad, proxy, redact, render, reverse, sequence, speedramp, sphere, stabilize, straighten, waveform |
| `verification` (checks or shows an artifact) | check, look, report, verify |

| Tool | After it wrote an artifact, run |
|---|---|
| audio, batch, cut, metadata, silence, sync | probe |
| export, loudness | probe, check |
| background, broll, caption, color, crop, deinterlace, denoise, fit, freeze, graphics, grid, insert, join, loop, multicam, overlay, pad, proxy, redact, reverse, sequence, speedramp, sphere, stabilize, straighten, waveform | probe, look |
| render | probe, check, look |
| check, cropdetect, look, probe, report, scenes, verify | nothing (they measure or are the verification) |

`requires_visual_verification` is true exactly for the `look` row; it is per
tool, not per run (audio-only `join`, `render` audio templates: `Look: not
needed`). `batch` writes per input only when a step names `{out}` (or a render
project); a step writing its default output unnamed is refused
(`step_writes_without_out`). Check-row and `--compare` detail:
`contract-tools.md`.

### Dry run, common encoder flags and plans

Dry runs print the commands they would run, report `dry_run: true` and
`verified: false`, never report an output probe, and (writing tools) write
nothing and run no ffmpeg — measured by test. Exceptions, per the contract's
`dry_run` field (the authority): `probe`/`check` read-only; `sync`, `multicam`,
`scenes`, `cropdetect`, `report`, `silence`, `loudness`, `stabilize` still
measure; `overlay` measures multi-line text on FFmpeg 8.0–8.1.0;
`metadata --auto-chapters`/`cut --snap beats` decode to measure; `render`/
`batch` dry-run each stage/step; `verify` ignores dry-run (`dry_run: false`).
Dry and real runs report the same missing filter/encoder; a `cut.py` copy plan
names possible later re-encodes in `possible_reencode_reason`.

`--codec h264|hevc|av1|prores` and `--quality N` (CRF; default 18, `proxy.py`
30) are on every re-encoding tool, resolved in one place (hevc: HDR Main10 with
tags, SDR 8-bit BT.709; av1: SVT-AV1, libaom fallback; prores: 422 HQ, needs
`.mov`/`.mkv`; h264 refuses HDR; default x264 SDR / x265 Main10 HDR; SDR tagged
BT.709 with pixels converted to agree; `export.py` refuses `--codec`).
`--hw`/`--no-hw` (same tools plus `export.py`; `render`/`batch` forward them)
use VideoToolbox on Apple Silicon, else NVENC for SDR h264/hevc when listed;
`FFMPEG_SKILL_HW=1` makes GPU the default except `export.py` presets; a build
without `libx264`/`libx265` but with VideoToolbox uses it unasked. What ran is
in `encoder`/`hw`. `FFMPEG_SKILL_ENCODE` (#576) holds house settings
(`codec=`, `quality=`, `preset=`, `hw=0|1`, `locked`): omitted flags take the
house value, `locked` conflicts and unreadable entries are refused before
ffmpeg runs (`error.reason: encode_policy`), never skipped.

`--plan FILE` is a dry run that also writes a plan (`plan_version: 1`, argv,
cwd, fingerprinted inputs, commands, `unbound_inputs`, verify steps);
`verify.py`/`render.py` refuse it. `render.py FILE` executes a plan, refusing
changed inputs (`plan_inputs_changed`, audited) before running the tool and its
verify steps. Audition clips, `fit.py` timing/crop/placed objects, `render.py`
clips/`--preview` and `sequence` fingerprints: `contract-tools.md`.

No tool keeps state or uses randomness (`deterministic_inputs` is `false` only
for `verify`/`cropdetect`). `idempotency_hint`: `bit_exact` (probe, check,
scenes, look, metadata, background), `content_equivalent` (encoding tools, cut,
sync, report, render without `--cache`), `cached` (batch; render with
`--cache`), `environment_dependent` (verify, cropdetect); GPU encodes are
`content_equivalent` at best. `provides` re-indexes all 41 tools and `crop` by
Capability id (`ffmpeg-skill.cut`, `EXPERIMENTAL`) and says nothing `tools[]`
doesn't; `capability_map` is the short hand-authored goal→tool table (sometimes
with fixed `params`, e.g. `video.reframe` → `fit` `{"fit": "crop"}`), added to
only for mechanical, judgment-free lookups — deliberately no `video.highlight`.

## Delivery table, templates, capabilities and doctor

`scripts/_platforms.py` is the one delivery table (destinations `tiktok`,
`reels`, `shorts`, `youtube`, `youtube-hdr`, `youtube-av1`, `x`, `linkedin`,
`facebook`, `podcast`, plus `broadcast`/`custom`): `frame`, `fps`, `spec`,
`safe`, `caption`, `preset`, `check`. `check.py`'s `SPECS` and `export.py`'s
`PRESETS`/`PLATFORM_OF` are built from it, so frame, loudness target, cap and
spec are one value (exceptions: `youtube4k` 2160p; no trim at YouTube's 12-hour
limit). `_platforms.resolve()` is the one alias map (`youtube-shorts`/`yt-shorts`
= `shorts`, `yt` = `youtube`, `instagram`/`ig` = `reels`, `twitter` = `x`, `fb` =
`facebook`). `render.py --template NAME INPUT` fills `templates/<name>.json`;
`all`/a comma list renders each destination plus a `<stem>_pack.md`. Shipped
templates set `check.content: true` (FAIL keeps the file, `kind: verification`;
platform-only via `--write-project` + `"check": {"content": false}`). Platform
exports report `loudness.normalized` and `loudness.ok` (`null` unreadable/too
short; `silent: true`, uncorrected, for a silent track).

Capabilities: `ffmpeg`, `ffprobe`, `encoder:`/`decoder:`/`filter:`/`bsf:<name>`,
`external:whisper`, `external:parakeet`; `required`/`optional` are unions over
tools, detection adds `available`/`missing`/`missing_optional` (`--static`
omits it). No environment values are printed — only lists, versions, binary
paths (read a pasted `doctor` before posting; paths can sit under a home
directory) and font paths. Whisper/Parakeet are optional for
`caption.py`/`silence.py --transcribe` (a supplied transcript also works);
`--engine auto` runs Parakeet for English, Whisper otherwise, and never runs an
English-only Parakeet on unnamed speech (`english_only`). Audio is never
uploaded.

`doctor` states per capability are `available`/`missing`/`unknown` (unreadable
listing, never folded into either other state); exit 0 all required available,
1 missing or below floor, 2 only unknown; `ok` only for 0. Its `tools` field
gives per-tool `usable: yes|no|unknown` with `missing`/`unknown`/`covered_by`/
`fix`. A `libx264`/`libx265` absence covered by VideoToolbox is in `covered_by`,
not `missing`. Also reported: the binary run and its source (macOS
`ffmpeg-full` substitution), `ffmpeg_license`, `ffmpeg_tested` (6.x–9.x),
`ffmpeg_security` (offline CVE table checked 2026-10-22), `gpu_encoders`
(build only), `hw`, and `fonts` (default, per-script incl. Vietnamese, emoji by
render probe) — informational where stated. Detail:
`contract-delivery-capabilities.md`.

## Invocation and JSON output

Structured arguments are canonical (CLI and MCP): positionals in
`input_schema.positional` order, `key` → `--key`, booleans bare, arrays
repeated, `output` → `-o`, `loudness.lufs` → `-I`, `--json` appended except for
`probe`/`look`. Dash-leading values go as `--flag=value`; dash-leading
positionals follow `--`. MCP `{"argv": [...]}` is `canonical: false` but bound
to the named script; nothing runs a shell or anything but the script, `ffmpeg`
and `ffprobe`. Every ffmpeg/ffprobe input carries `-protocol_whitelist file`.
`FFMPEG_SKILL_ROOTS` confines inputs/outputs to named absolute directories
(temp and `templates/` always allowed, fonts unchecked), refusing outsiders
before ffmpeg runs, dry runs included.

Success (exit 0): one `output_schema` document with `status: "completed"`,
`output`, `dry_run`, `commands`, and output `probe` when a file was written
(`probe` prints its measurement directly). `verified` requires the artifact
written, probed (exists, non-empty, ≥1 stream — not just ffmpeg's exit code; a
0-byte artifact is removed, `kind: output`) and every `verification` step met.
`lossless` requires a traced stream-copy write with no re-encode. Dry runs:
`verified`/`lossless` false, unmeasured fields absent/null. Non-finite numbers
become `"-inf"`/`"inf"` strings or `null`. A result that is not the one asked
for says so: unmeasured steps fail with a `reason`, `unverified` travels with
the verdict, deliberate changes are fields. Exceptions: `export.py` loudness
miss stays `completed`, `verified: false`; a single-file video delivery (not
GIF) missing a required property (stream, codec/profile/pix_fmt, preset size/
fixed fps, duration/`--max-mb`) exits 1, `kind: verification`, file kept.
`fit.py --duration` beyond a 1.15× implicit speed factor is refused
(`fit_method_required`) unless `--method`/`--smooth` chooses.

Failure (non-zero; 127 missing ffmpeg/ffprobe): stderr message plus, with
`--json`, `{status: "failed", exit_code, error: {kind, message, code,
retryable: false, hint?, reason?, details?}, commands}`. `kind`: `input`,
`ffmpeg`, `output`, `missing_tool`, `timeout`, `verification`, `interrupted`;
`code` merely relabels it. Refusals carry stable `error.reason` (catalogue:
`json_output.error_reasons`) and `error.details`, forwarded by tools that run
others; existing outputs are refused without `--overwrite` before anything
runs, dry runs included. Timeout/interrupted exits 124 or 130/143 and claims
"nothing was written" only when true. Self-made decisions land in
`diagnostics: {warnings, fallbacks, skipped}` and on stderr; `source_carry`
reports kept/dropped subtitles/chapters/cover art/timecode etc. Per-tool keys:
`contract-json-keys.md`; failure/audit/usage detail:
`contract-results.md`.

## MCP relationship

`mcp/server.py` is a transport with no tool table of its own: argparse →
ToolSpec `input_schema` → contract → MCP `tools/list` `inputSchema`, derived at
start-up (name, one-line description, contract order); the structured-arguments
note goes once in `initialize` instructions. Adding/removing/editing a script
changes the MCP surface with no `mcp/` edit. Progress notifications echo
`progressToken`, strictly increasing, ≤2/second, no `total`; none for dry runs
or tokenless calls. Schemas never list `json`/`progress` (the transport sets
them; sending them is not refused).

Annotations: `readOnlyHint` for `probe`/`check`/`cropdetect` (MCP refuses their
`--plan`, writes nothing); `destructiveHint: true` for the rest (`overwrite`
replaces files). Hints are not a security boundary.

### Default `tools/list` surface: core 12, opt-in for all 41

Default `tools/list` is only the core dozen (`render`, `look`, `caption`,
`export`, `check`, `fit`, `cut`, `audio`, `loudness`, `graphics`, `silence`,
`probe`), saving context for 29 rarely-called schemas. All 41 tools and `crop`
remain callable by name, and the contract describes all of them.
`FFMPEG_SKILL_MCP_FULL=1` lists all 41; `FFMPEG_SKILL_MCP_TOOLS=a,b` lists a
named subset in contract order (blank = default, unknown name = error, full
wins). `prompts/list`/`prompts/get` serve five recipes (`reel`, `podcast`,
`multicam`, `delivery_check`, `hdr`) naming command lines, never guessing a
path/platform. Translation detail: `contract-mcp-pacing.md`.

A planning agent: run `contract --json` once, register skill/tools by id;
resolve `capabilities.required` against `available`; pick by `role`,
`inputs`/`outputs`, `video_required`, `audio_only`; build from `input_schema`,
plan with `--dry-run`; run, parse `output_schema`, run `verification.tools`
(adding `look` when `requires_visual_verification` and the output has video).
Measurement documents are ffmpeg-skill's own shapes — convert in the adapter;
there is no agent-specific code.

Where things live: `scripts/_platforms.py`, `templates/*.json`,
`scripts/_contract.py` (generator/doctor), `bin/install.js`,
`tests/test_contract.py`, `evals/contract/`, `tests/release_check.sh`.

## Pacing profiles and the independent master gate

`silence.py --extract-profile` builds a `pacing-profile@1` from references (or
presets `sns-short`/`youtube-talk`/`podcast-natural`: target/maximum pauses
90/180, 240/400, 500/950 ms); `--profile` applies it with `--protect-ranges`
(original-input times), dry runs return the full plan untouched, and saved
plans replay via `render.py` with fingerprint checks. Verification recomputes
from the source, and apply runs that gate on a staged master before publishing
— failure exits nonzero, destination untouched. Algorithm and click check:
`contract-mcp-pacing.md`.

## Detail Files

- `contract-history.md` — full stability table, deprecation policy/waivers, what 2.0/3.0/4.0 changed and migration. Open when deprecating, removing, versioning, or migrating a caller, with `muse.read`.
- `contract-tools.md` — ToolSpec semantics, dry-run exceptions, encoder-flag/colour resolution, plans, audition/preview, repeatability, `provides`/`capability_map`. Open for an exact field or dry-run/plan question, with `muse.read`.
- `contract-delivery-capabilities.md` — delivery table/templates, transcription engines, every `doctor` field. Open for a preset/template or `doctor` question, with `muse.read`.
- `contract-json-keys.md` — exhaustive per-tool `--json` keys by release. Open when reading a specific result key, with `muse.read`.
- `contract-results.md` — invocation/path confinement, success/failure documents, refusal reasons, diagnostics, audit/usage records. Open when handling a failure or diagnostic, with `muse.read`.
- `contract-mcp-pacing.md` — MCP derivation/translation/annotations/prompts and pacing profiles. Open when changing the MCP surface or using pacing, with `muse.read`.
