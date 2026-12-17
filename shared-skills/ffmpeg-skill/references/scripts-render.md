# Script reference — Render projects

render.py in full: project stages, fused vs staged encode, preview, compare-project, plans, cache, work directory, chapters/check stages. Open before a multi-step render project. `--help` on the script lists every flag.

### render.py — the whole edit in one project.json
```
render.py --init project.json                # starter file
render.py project.json [--fast] [--dry-run] [--stop-after STAGE] [--work DIR --keep]
render.py project.json --cache DIR [--from STAGE]    # reuse identical stages from a previous run
render.py plan.json [--audit-log FILE]       # execute a plan written by <tool> --plan plan.json
render.py project.json --export-timeline edit.xml|edit.fcpxml|edit.edl|edit.otio   # the cut for an editor, nothing rendered
render.py project.json --intermediate-preset medium   # the stages' own encoder preset instead of superfast
render.py v2.json --compare-project v1.json   # check the render changed only what the project edit changed
render.py project.json --staged               # every stage writes its own file (the default before #357)
render.py project.json --preview              # the whole project as laid out, small and fast: <output>_preview.mp4
```
One encode (#357): a project of one uncut clip whose stages are `fit`, `captions` and `loudness`
(any of them) before a platform `export`, as every video `--template` with `--cues` and no logo,
title or graphics, is encoded once. fit, caption and loudness run as themselves up to their encode
(captions laid out against the frame fit plans, loudness measured on the source) and the export
reads the source through their filters: one lossy generation instead of three, and on a 30 s 1080p
reels render about half the time (docs/design-decisions.md has the measurement). `render_path` says `fused` or `staged`, `render_path_reason` why
a project was staged (`--staged`, `--cache`, `--stop-after`, `--preview`, a cut, a graphics/overlay/audio/silence
stage, a VFR, rotated, HDR or multi-track source, a fit that retimes or trims, emoji drawn as overlays).
`--preview` (#581) runs every stage at the project's own frame with the `--fast` preset, so captions,
graphics and overlays sit where the final's do, then `proxy.py` makes the delivered picture small (the
short side 540, never enlarged) as `<output>_preview.mp4`; the output itself is not written and no
check runs; the result says `preview: true`. It refuses `--stop-after`, `--export-timeline`,
`--write-project`, `--compare-project`, a plan, a template pack and an audio-only output.
Every result (a dry run's too) has `clips`: each clip's `speed_factor` and, for a one-clip project,
the fit stage's `crop` or `placed` (#581); a dry run takes the window from fit.py's own dry run of the
clip's picture when the fit stage's input is a cut not yet written. Several clips are framed by
join.py and have none.
A real render first runs its own dry run; when that is refused because a stage needs a filter or an
encoder this build lacks (`filter_missing`, `encoder_missing`), the real run is refused with the dry
run's document before the first stage encodes, not after the stages before it (`waveform.py` with a
title or captions does the same).
`--compare-project OLD.json` (#442 phase 4) takes the expected change from the edit instruction,
not from what the agent says it did: the difference between OLD.json and this project becomes
`check.py --compare OLD's-output` with `--expect-changed`, `--expect-audio-changed` and
`--expect-removed`, run after the last stage. Keep the previous project and its render (copy
`project.json` to `v1.json` before editing, and give the new one another `output`). What maps: a
caption cue whose text or times changed is its own span (every cue when a style key changed or
the cues are an ASS file); an overlay or graphic entry added, removed or changed is its old and new
window (no end: to the end); `brand`/`template` are the whole picture, `audio`/`loudness` the whole
sound, `export` both; a later `in` on the first clip and an earlier `out` on the last are removed
spans in the previous render's time, and the cues and layers that moved with the head keep their
content (a video layer, a graphic running to the end, a fading whole-clip overlay and, under an
audio block, a loudness stage or a normalising export, the sound do not). Anything else on the
timeline (a clip added, removed or re-timed otherwise, `transition`, `silence`, `fit`, `frame`,
`audiogram`, `snap`) is refused before the first stage, `--dry-run` included
(`project_diff_not_derivable`, each reason in `details.not_derivable`), since the check would rest
on a guess. The result's `compare_project` holds the derived values, the `differences` they came
from, check.py's document and `ok`: its `change_scope` and `audio_change_scope` rows; `ok: false`
fails the render (`kind: verification`, the file kept). Spans are the window as written, ends
included (an overlay `"end": 2` draws on the frame at 2.000 s, so a 2 s head trim leaves that frame
changed); the floors and limits are check.py's (`references/scripts-check-batch.md`). Not with `--stop-after`,
`--export-timeline`, `--write-project`, a pack or a plan.
The optional `stage_pictures` object keeps the fit and export stages' frame geometry under
their stage names. Each report measures its own stage's frame and counts cropped pixels
from that stage's input. `picture` carries the last sizing stage's report when available.
Cache hits replay recorded geometry. Dry runs omit both fields.
A `captions` block with `text` (a cue file) delivers the SRT the captions stage generates as
`<output>.srt` beside the output (`caption_srt`), guarded with the output before the first stage;
it is not delivered (a `caption_srt_not_delivered` skip) when the stage came from `--cache` or the
export trimmed the delivery. A Ctrl-C while a stage that writes the delivery runs (the export)
names a file it had already written there as kept, unverified; a file that was there before and
that the stage left alone is not claimed, and the work directory's files are not called kept when
the directory goes at exit. A stage's `--cache` key also covers the logo and font file its
`--brand` file names.
`--intermediate-preset` (2.15; default `superfast` since 2.16, `veryfast` in 2.15): when the project has an export stage that
re-encodes (any preset but `copy`) and the run goes that far (no `--stop-after` before it), the
stages before it that encode with x264 or x265 (clips, fit, join, silence, captions, graphics,
overlays, audiogram; x265 on the HDR path) encode with this preset instead of `medium`. export.py re-encodes their output and its own
preset sets the delivered quality, so the earlier `medium` passes cost time the file does not
keep: a 30 s 1080p reels render took 41.7 s instead of 51.8 s on FFmpeg 8.0.1 (SSIM 0.997
between the two deliveries); `superfast` (2.16) took it to 30 s from veryfast's 33 s on 8.0.1, the
same time on 6.1, at the same quality. `medium` restores the stages' default; `--fast` still overrides
everything; a stage given its own `--preset` keeps it. The result names it as
`intermediate_preset` (`null` when not applied, and on a one-encode render, which has no intermediate).
`--export-timeline FILE` (2.1) writes the project's cut as an editor timeline instead of
rendering it: `.xml` (Final Cut Pro 7 XML / XMEML v5: Premiere Pro and Resolve natively),
`.fcpxml` (FCPXML 1.10: Final Cut Pro, DaVinci Resolve), `.edl` (CMX 3600: Premiere, Resolve,
Avid) or `.otio` (OpenTimelineIO JSON: Resolve natively, others through
OTIO's adapters). Clips keep their in/out and speed (an M2 line, a `timeMap`, or a
`LinearTimeWarp`). XMEML writes a `Time Remap`; a retimed clip's start sits on its speed-adjusted grid, and
`timeline.notes` says when that moves it by more than half a source frame. It refuses speeds above 100x; `.fcpxml` and
`.otio` keep the exact source range. `transition` becomes a cross dissolve centred on each cut. XMEML's clips
abut at that cut and use their trimmed source handles under the transition, so its span and cut match FCPXML and OTIO; the clips are trimmed so the
timeline is exactly as long as `join.py`'s crossfade would render it; `audio.music` is its own
track; inline `chapters` are markers. Times take the render's own grammar (`"0:05"`,
`hh:mm:ss:ff` at the source's fps; an `out` past a source's end ends at it, as the render
cuts it, with a note; a chapter metadata.py would refuse is refused). Source positions count
from each source's start timecode (EDL source timecodes at the source rate, drop-frame where the source's is;
the FCPXML asset's `start`; OTIO's `available_range`), so a conform
finds the frames (3.1.6). XMEML can state only an integer timebase plus an NTSC flag, so `.xml`
keeps the sequence rate strict: each `<file>` uses the source rate labelled as the nearest whole rate or, for the
24/30/48/60/120 family only, the nearest NTSC rate, in either case strictly within 0.1%,
while clipitem in/out are counted at the sequence rate; otherwise it refuses the source by name with `.fcpxml` and
`.otio` instead. The sequence is the project's `frame` sized by
fit.py's rule (`{aspect 16:9, width 1920}` is 1920x1080; an aspect alone takes the export
preset's size when the preset has that aspect; an aspect fit.py refuses, such as `16/9`, is
refused unless the project's own `fit.aspect` replaces it in the render), with the project's
`fit` object's aspect, mode, sides and rate in place of the frame's where it gives them, as
the render's fit stage takes them, for one clip or several (#526). A multi-clip
project with an effective `fit: crop` crops each source into the delivery canvas
at the join, so a clip of another aspect fills the frame without padding (#552).
A clip of another aspect gets its spatial conform in FCPXML (`adjust-conform`: `fill` for `frame.fit: crop`,
`fit` for pad); XMEML has no conform field that Premiere and Resolve both honour, so XMEML,
EDL and OTIO leave it to the editor and name it in `not_exported`. XMEML writes a retimed clip's
in/out/duration in the speed-adjusted sequence timebase, so `out - in` equals `end - start`; the
video and linked A1 clipitems carry the matching constant Time Remap effect (`mediatype` video
and audio respectively). A1 gets the matching Cross Fade (+3dB) under a
video dissolve when both clips have sound; in XMEML, when only one has, the sound is cut, not faded, and
`timeline.notes` says so. The music bed stays on its own track. Everything else in the project -- captions,
graphics, overlays, the silence cut, fit, a reframe the format cannot state (and `blur`'s
background), audio processing, loudness, export -- is listed in the result's
`timeline.not_exported` and on stderr, never dropped silently. Media paths are absolute file URLs to the sources, nothing is
copied or encoded, and the existing-output rule applies (`--overwrite` to replace). The
timeline follows the project's numbers exactly; a render of the same project can come out a
few frames longer, because `join.py` offsets its crossfades by each part's container duration,
audio included.
A plan is a single tool's dry run as an artifact: `cut.py in.mp4 --start 2 --end 8
--plan cut.json` writes `{plan_version, tool, argv, inputs (path, size, sha256 of
head+tail), unbound_inputs, commands, output, verify}` and runs nothing
(`unbound_inputs`: inputs that did not exist yet, so carry no fingerprint).
`render.py cut.json` re-fingerprints the inputs (refusing, `kind: input`,
`error.reason: plan_inputs_changed`, if any changed since the plan: every input's
`{path, status, expected, actual}` -- `actual` `"missing"` for a file that is gone --
plus `plan_sha256` and `checked_at` are in `error.details`, and one JSON line goes
to `<plan>.audit.jsonl`, or to `--audit-log FILE`; a log that cannot be written is
a `diagnostics.warnings` entry, never the failure, and a `--dry-run` writes none),
runs the tool with the planned argv, then the verify steps (probe; `check`
for a `--platform` or a platform export preset; add `"content": true` to a check
step for the black/frozen/silence rows), and reports `plan`, `plan_sha256`, `tool`,
`tool_result`, `check` and `unbound_inputs` (each also a `diagnostics.warnings`
entry: nothing checked those files). Show the plan to the user, get the yes, execute:
one round trip instead of re-deriving the command.
Render's `verified` is every stage's: each stage's own verification steps (beyond
its intermediate's probe) are in the result's `verification`, tagged with `stage`,
and each stage's notes are in `notes`, prefixed with its tool -- an export that
misses its platform loudness leaves the render `completed` with `verified: false`
and the note naming the fix. `"check": {"platform": ...}`, `{"content": true}` or
both run `check.py` after the last stage (content alone: the black/frozen/silence
rows, youtube's spec assumed, as `check.py --content` without `--platform`); under
`--dry-run` the check is a `check_dry_run` entry in `diagnostics.skipped`.

`"export": {"preset": "reels", "normalize": true}` forwards `export.py --normalize`
so the rendered file meets the platform's loudness without a separate pass. Since
1.9.0 it is on by default when the preset is a platform's (`youtube`, `youtube4k`,
`youtube-hdr`, `youtube-av1`, `reels`, `tiktok`, `shorts`, `x`, `linkedin`, `facebook`:
`export.PLATFORM_OF`) and the project has no `loudness` stage; `"normalize": false` opts out.

`"audio": {"stems": {"dialogue": -2, "music": -18, "effects": -24}}` names one
level per element of the mix: `dialogue` is the main track's gain, `music` the
bed's level, `effects` the level of the third file `"audio": {"effects":
"sfx.wav"}` adds (never ducked). Each maps to the flag of the same meaning
(`--gain`, `--music-volume`, `--effects-volume`); an explicit flag next to a
stem wins, and a stems level with no file to apply it to (`effects` without
`"effects"`, `music` without `"music"`) is refused, `kind: input`.
`"audio": {"voice": "light"|"medium"|"strong"}` picks the voice strength
(`true` is `medium`).

An `overlays[]` entry draws one of `"logo": true`, `"image"`, `"text"` or
`"video"` (#326: a picture-in-picture or green-screen layer, `overlay.py
--video`), with `position`, `scale`, `opacity`, `start`, `end`, `margin`,
`platform` (and `fade`, `box`, `font*` for the still/text kinds) mapping to
overlay.py's flags. `scale` is the layer width in px for a logo, image or
video (`"scale": 480` is 480 px of the delivered frame, because the stage
runs after `fit`). A text entry's size is `font_size`; `scale` on a text-only
entry is refused (`kind: input`) rather than drawn at the default font size.
`"chromakey": "0x00ff00"`, `"chromakey_similarity"` and
`"chromakey_blend"` key a colour out of the video layer. A template's
safe margins apply as they do to a logo. Also refused before the
first stage: `video` together with `logo`/`image`/`text` in one entry (a
logo, image and text together still draw the first of them, as before), a
`chromakey*` key without `video`, `chromakey_similarity`/`_blend` without
`chromakey`, and a layer file that does not exist (under `--dry-run` too: no
earlier stage writes it). The layer's content is in the stage's `--cache`
key, so replacing the file re-runs `overlays` and what follows it; paths are
relative to the project file; `--export-timeline` lists the layer under
`not_exported`.

`"chapters"` is a chapters file path, or an inline list of `{"at": TIME,
"title": STR}`; it runs `metadata.py` on the delivered file as the last stage
before `check`, so the markers are in the file that ships (streams copied). The
entries and the file path are validated before the first stage runs, and the
stage plans its `metadata.py` command under `--dry-run`/`--plan` like every
other stage, so the plan lists `chapters` and the run does the same work. An
inline title is one line: a line feed, carriage return or NUL in it is refused
(`kind: input`), since the chapters file holds one `TIME TITLE` line per chapter
and FFmpeg ends a title at NUL. Under `--dry-run` the list is written to a
temporary file, not into the work directory.

**`--stop-after export`** stops once the delivery is written: the chapters and
check stages do not run (and their sections are not read). **Without an export
stage** the delivery is the last stage's file copied as it is (`.mp4`, or the
audio container of an audio-only output), so an output named for another
container (`.webm`, `.mkv`) is refused, `kind: input`, before the first stage
when the copy is certainly an intermediate and at the copy otherwise (a single
uncut clip that no stage touches is its source, copied as it is); `.mov`,
`.m4v`, `.m4a` and `.3gp` are the MP4 family and are accepted.

**The work directory.** Without `--work`, each run makes a new
`<output>_work_<pid>_<random>/` beside the output and removes it at exit (kept
with `--keep`, or by a `--stop-after` preview whose output is in it). `--work
DIR` is used as given and never emptied; a stage file an earlier render wrote
there, still unchanged (size, mtime, inode: `DIR/.ffskill-render-stages.json`
records them), is replaced without `--overwrite`, while any other existing file
is refused as before. A `--dry-run` writes nothing there and removes a `--work`
directory it had to create.

**`--cache DIR` (1.17)** reuses the artifact of a stage that already ran with
exactly the same arguments and the same inputs. Opt-in only: **there is no
default cache directory** — one appearing on someone's disk unasked would
contradict this tool's "a plan leaves nothing behind" posture. The key is a
sha1 over the stage name, the tool, its arguments (every existing path replaced
by its content hash), the input hashes, the **forwarded** flags (`--fast`,
`--overwrite`, `--timeout`; render.py has no `--codec`), the GPU setting (`--hw`/`--no-hw`,
`FFMPEG_SKILL_HW`), the output's extension, and **the ffmpeg
build banner, the skill version and the contract version**. `--fast` matters as
much as any of them: it rewrites every child's preset to `veryfast`, so without
it in the key a `--cache --fast` draft would be served back to a later run that
asked for the delivery. The banner rather than `major.minor` because two 7.1.x
builds with different libx264 produce different bytes from the same command. Those last three are in the key deliberately: a
different build simply *misses* rather than being asked to trust a file it did
not write, and a stage whose implementation changed cannot serve back an
artifact the old one produced. Each entry is `DIR/<key><ext>` plus a
`DIR/<key>.json` sidecar (stage, versions, creation time, size, seconds). A hit
hardlinks the artifact into the work directory, or copies it where the
filesystem will not link — never moves it, since the cache has to outlive the
run's own cleanup. A miss is work to do, not an error, but never a silent one:
`cache.miss_reasons` says why each stage missed (`not_cached`, `sidecar_missing`,
`artifact_missing`, `sidecar_corrupt`, `artifact_truncated`, `no_output_path`, and
`destination_not_owned` when the file already at a stage's path in `--work` is not one this
render wrote: the stage runs and refuses it by its own overwrite rule), and a
damaged entry (`sidecar_corrupt`, `artifact_truncated`) is also a
`cache_entry_damaged` warning and a line in `DIR/.ffskill-audit.jsonl`. A sidecar keeps
the stage's `verified`, `verification`, `notes` and `diagnostics`, and a hit replays
them, so a cached stage counts toward the render's `verified` as a live one does. A
store that fails is a `cache_store_failed` warning (the run is unaffected). The key is made
again when the stage ends: a stage whose inputs (a `--brand` file's logo or font included)
changed while it ran stores nothing, a `cache_inputs_changed` skip (#540); a change undone
before the stage ends is not seen.

A stage whose flags changed misses the cache, so editing the captions block (for
example to `"fit_size": "off"`) re-runs captions and everything after it and
serves the earlier stages from the cache. A file is keyed by its name, size,
modification time (in nanoseconds; in whole seconds up to 3.8.4) and
first and last MiB, the batch cache's key (`batch.file_key()`); a file whose
mtime was set back to the old value keeps its key. The chapters file an inline
`chapters` list is written to is new every run, so it is keyed by its content
instead, and the chapters stage hits when the delivery under it is the cached
one (an export served from the cache; a delivery copied without an export stage
is a new file, and misses).

`stages_done` is unchanged: a cached stage is still a stage that happened.
Nothing is written under `--dry-run`, which instead reports `cache.would_hit`.
Result: `cache.dir`, `cache.ffmpeg`, `cache.hits`, `cache.misses`,
`cache.miss_reasons`, `cache.saved_seconds`, `cache.entries`. `--from STAGE` starts at that stage and
takes every earlier one from the cache; without `--cache`, or when an earlier
stage is not there, it refuses (`kind: input`) rather than quietly re-encoding
what it promised to skip. An unwritable cache directory is `kind: output`.

`"snap": {"to": "beats", "tolerance": 0.12, "min_confidence": 0.5, "source":
"music.mp3"}` at the project root (or inside one clip) forwards `--snap beats`
to the clip cut for every clip that has `in`/`out`; the measured grid comes back
in the render result's `snap`. A project without `"snap"` builds the command
line 1.16 built.

Stages: clips (cut, optional speed) → join (transition; a project's default is a 0.5 s `fade`,
unlike `join.py`'s own `--transition none` default) → silence → fit →
captions → graphics → overlays → audio → loudness → export → chapters → check. Keys mirror the
CLI flags of each script (see the docstring); a key `render.py` does not read -- at
the top level or in any stage/clip object -- is refused (`kind: input`) naming the
key and the nearest valid one, never silently ignored. Use it whenever an edit has
more than two steps or the user is likely to ask for changes: edit the JSON,
re-render, and the result is reproducible. `--dry-run --json` prints the
complete command plan for review.

