# Script reference — Check and batch

check.py (platform compliance, guidance vs requirement, compare/change-scope, content and legal-levels rows) and batch.py (recipes, cache, parallel jobs, watch). Open before delivery checking or folder batches. `--help` on the script lists every flag.

### check.py — pre-delivery compliance
```
check.py INPUT --platform youtube|shorts|reels|tiktok|x|linkedin|facebook|broadcast|podcast|custom [--no-loudness] [--content] [--compare REF [--expect-changed SPAN[@X,Y,W,H]|none]... [--expect-audio-changed SPAN|none]... [--expect-removed SPAN]... [--change-grid 32|64|96] [--change-floor N]] [--levels bt709|ebu-r103 [--levels-window S] [--levels-tolerance PCT]] [--expect-identity SIZE:MTIME_NS] [--json]
         [--max-duration S] [--aspect 9:16] [--lufs -14] [--tp -1] [--max-mb N]
```
PASS/WARN/FAIL per check with the script that fixes it. Run it as the final
step before reporting a deliverable; fix FAILs, mention WARNs. Without
`--platform` the youtube spec is assumed and the judgement rows (duration,
aspect, fps, resolution, loudness, true peak) come back as WARN with a `notes`
line, not FAIL: name the platform when the file is a delivery for it.
Every row carries `basis`: `requirement` or `guidance`. The `duration` and `file size` rows are
`guidance` when the limit is the platform table's: a file over it (or whose length or size could
not be measured) is WARN, not FAIL, with a `reason` that names the table's date
(`_platforms.UPLOAD_LIMITS_AS_OF`), and it does not make the exit code non-zero by itself. Upload
limits change often and belong to whoever uploads, who checks the platform's current one; the
encoding rows (codec, aspect, resolution, fps, pixel format, colour, loudness, true peak) are
unchanged. `--max-duration S` and `--max-mb N` state the caller's own limit, on any platform
including `custom`: those rows are `requirement` and FAIL when over or not measured (with no
`--platform` at all, `duration` is WARN like the other judgement rows).
`--platform podcast` adds two informational rows: `channels` (PASS for mono or
stereo, WARN above — podcast players downmix 5.1 unpredictably) and `chapters`
(PASS when the container carries at least one marker, WARN `none` otherwise —
write them with `metadata.py --chapters`). Neither can FAIL a delivery, and
neither appears for another platform. Since 1.14 the per-platform numbers (duration, aspects,
minimum height, fps, codecs, size, LUFS, true peak, SDR-only) come from the one delivery table
in `scripts/_platforms.py`, which `export.py` and the `render.py` templates read too -- so the
loudness a preset normalises to and the loudness this tool checks are the same value by
construction, not by two lists agreeing.
The `audio` row FAILs (under a loudness target; WARN without one) on a present-but-silent track (peak <= -50 dBFS, the join/audio
`--silence-threshold` default): measured from the loudness pass, or with one volumedetect
pass when `--no-loudness` (or a spec with no loudness target) skips it.
`--expect-identity SIZE:MTIME_NS` (2.24) ties the check to one run's output: every writing tool
reports `output_identity: {size, mtime_ns}` for the file it wrote, and check.py reports the file it
graded as `input_identity`. With the flag an `identity` row FAILs when they differ, so a check after
a run that failed (leaving an older file at the path) or that another run overwrote does not pass
someone else's file. `--compare REF` (2.24) measures the picture against a reference in one pass
(ffmpeg's `ssim` and `psnr`, frames paired in decode order): a `similarity` row with the mean SSIM,
the worst frame and its time, and the mean PSNR (`identical` when every pixel matches); WARN under a
mean SSIM of 0.98. Frames of another size are not compared (WARN, "not compared"); a different frame
count is compared pair by pair and named in `notes`, since a dropped frame shifts every later pair.
`--expect-changed` (with `--compare`) declares where the picture is allowed to differ from the
reference, and a `change_scope` row grades the measurement against it: `--expect-changed 12-18`
(a span in this file's time, both ends included, repeatable), `12-18@0,880,1920,200` (only that
rectangle of displayed pixels during the span) or `none`. A change anywhere else is a FAIL with
its span, frame count and place, and a `look.py --compare` command at its start; a declared span
in which nothing changed is a WARN (the edit probably did not apply); two files that are not
encoded alike (codec, pixel format or frame rate) are a WARN and a note. **When the two cannot be
compared (another frame size, another frame count, an unreadable frame count or a failed pass) the
row is FAIL**, since "not measured" must not read as "nothing else changed". The measure: both
pictures as 8-bit RGB, subtracted, each frame area-scaled to 32x18 tiles; a tile changed when its
largest channel is above the floor (`--change-floor`, default 24 of 255). `--change-grid 64` or
`96` (#442) cuts the frame finer, 30 or 20 px tiles at 1080p, with floors of 32 and 48 measured
across libx264, libx265, libsvtav1, libaom-av1, libvpx-vp9 and ProRes; it is refused where a tile
would be under 20 px (64 needs 1280x720, 96 needs 1920x1080). A 24x24 logo at 1080p is under the
default floor and found at 96. The JSON
`change_scope` document has `declared`, `observed`, `undeclared`, `declared_unchanged`, `floor`,
`tile` (the grid used), `frames` and `quiet_peak` (the largest tile that stayed under the floor: how close the
unchanged part came). Limits: a change much smaller than a tile is diluted (a full-contrast
change needs about a tenth of a tile, 19x19 px at 1080p on the default grid); a faint shift over the whole picture
stays under the floor in every tile, and `similarity` is the row for that; it compares the
picture only; an edit that changes the length cannot be paired and FAILs as not compared, unless
`--expect-removed` declares what it cut (below). Compare
two renders made with the same encoder settings: a different preset alone moved every frame's
largest tile to 11 in the measurements behind the default.
`--expect-audio-changed` (#442, with `--compare`) is the same for the sound, same-length edits only
(or with `--expect-removed`):
`--expect-audio-changed 2-3` (a span in this file's time, both ends included, repeatable) or `none`;
a rectangle is refused. Both first audio tracks go to 48 kHz stereo, are subtracted per channel and
cut into 0.1 s windows; a window changed when the difference is louder than -3 dB against the
louder file's own level in it (a codec's error is a fraction of the signal; replaced or muted sound
is 0 dB or more), or the two files' levels in it are more than 2.5 dB apart (a gain change). A
difference under -70 dBFS and a level under -60 dBFS are not compared. The `audio_change_scope`
row and document (`declared`, `observed`, `undeclared`, `declared_unchanged`, `window`, `floor`,
`windows`, `quiet_peak`) follow `change_scope`: FAIL on a change outside the declaration with its
time, and FAIL when not compared (a length more than 0.1 s apart, a missing track, a failed pass);
WARN when a declared span did not change, or when codec, sample rate or channels differ. Spans
are placed on whole windows; a final stretch under one window is not compared. Limits: a gain
change under about 3 dB, or a change confined to a few milliseconds, stays under the floor; sound
at 32 kbps stereo AAC or 64 kbps Opus on noise-like material reads as changed (the codec is then
what is measured); no flag sets the floor.
`--expect-removed START-END` (#442 phase 3, repeatable, with `--expect-changed` or
`--expect-audio-changed`) declares a span of the reference's time that the edit cut out. The
reference is compared with those spans taken out: a reference frame whose time is inside one (start
included, end not) is dropped, and its sound is cut at the same instants and joined. The declared
change spans stay in this file's time. The mapping is declared and not detected: when the counts
still disagree (frames, or a length more than 0.1 s apart) the row FAILs as not compared and says
how many were left; when they agree but a different part was cut, the picture after the join
differs and FAILs as an undeclared change. Both documents gain `removed`. A stream-copy cut lands
on packets: in the measurement its AAC sound came out one packet (21 ms) late, which reads as
changed throughout on noise-like sound; check the sound of a re-encoded (`cut.py --accurate`) cut.
`--content` (opt-in, one decode pass) adds three rows: `black` (share of the duration that is
black: WARN > 10%, FAIL >= 95%), `frozen` (longest frozen span: WARN > max(3 s, 30% of the
duration), FAIL when it covers >= 95%, i.e. the whole video) and `silence` (share below
-50 dBFS: WARN > 50%, FAIL >= 95%); since 2.17 one more audio-only pass adds `dropouts`
(gaps of digital silence, <= -80 dBFS for 20 ms to 1 s with sound on both sides -- lost audio
at a join, a glitched decode; WARN when there is any, never FAIL, because a noise gate makes
them on purpose); since 2.23 one more video pass adds `flashes` (single frames that differ from
both neighbours by >= 12/255 mean luma while the neighbours differ by at most a quarter of that
-- a stray frame at a cut, a decode glitch; WARN when there is any, with the first five times,
never FAIL, because a camera flash or a strobe is real) and a one-frame decode adds `first frame`
(WARN when it is one flat colour, luma spread < 4/255: the frame a feed's autoplay shows first).
Since #574 `frame timing` reads every frame's time from the packets (no decode) and holds the
steps to the file's own median step, not to the stated rate (a file with dropped frames states
an average rate the gap has already lowered): a step more than 1.5 median steps long is a gap of
round(step / median) - 1 missing frames, WARN with the first five times; a repeated time is FAIL;
one frame PASSes. A phone that lowers its rate in low light makes gaps on purpose, so they are a
WARN, never a FAIL.
A render project enables it with `"check": {"platform":
"reels", "content": true}`.
`--levels bt709|ebu-r103` (opt-in, one more decode of every frame) adds a `legal levels` row: the
share of luma samples and of chroma (Cb and Cr) samples outside the standard's legal range, counted
exactly in every frame (each plane through `lutyuv` as an out-of-range mask, its mean read by
`signalstats`; chroma at its own subsampled resolution), the worst frame and its time, and min/max
Y/U/V (a decode that fails part-way is `could not measure`, never a share of the frames read). `bt709` is the nominal range, 16-235 luma and 16-240 chroma at 8 bits (64-940 / 64-960 at
10); `ebu-r103` is EBU R 103's tolerance, luma -1 %..103 % (8-bit 14-241) and chroma as far as RGB
-5 %..105 % reaches (8-bit 5-251). Limits scale with the depth of the planes (nv12 is 8-bit) and round inward. The row
FAILs when one frame has more than `--levels-tolerance` (1 %) of its luma or chroma samples out; it
WARNs, unmeasured, on an RGB or grey picture, and a full-range file is counted against the
limited-range limits with a note. The JSON `levels` document holds the same per clip and per
`--levels-window` seconds (10; 0 for the clip only), plus `brng_pct` (signalstats' BRNG: pixels
with any component outside the fixed nominal range). It counts Y'CbCr codes; it does not convert
to RGB, so an RGB gamut error inside legal Y'CbCr codes is not counted.

### batch.py — same recipe over a folder, cached
```
batch.py FOLDER --recipe batch.json [--force] [--watch SECONDS] [--jobs N|auto] [--json]
```
`batch.json` holds either `steps` (a list of script argv with `{in}`/`{out}`
placeholders, chained) or `project` (a render project applied per file).
Outputs land in `output_dir` with `suffix`, named with the source's extension
unless the recipe sets `ext` -- except a `.webm` source, whose output is `.mp4`
(the steps re-encode to H.264/AAC, which WebM cannot hold; a recipe that keeps
WebM sets `"ext": "webm"`). `glob` matches names without regard to case on every
platform (`"*.mp4"` finds `GOPR0001.MP4`; the letters inside a `[...]` class keep
theirs), and a glob that matches nothing is a note. A cache skips files already
done with the same recipe: an item's key is its source's `file_key()` (name,
size, mtime in nanoseconds, first and last MiB), the recipe, the GPU setting,
the files the steps name (a path built from the first step's `{in}`, such as
`--image {in}.png`, keyed per item by that file's content; one built from a later step's
`{in}`, an intermediate, makes the item run every time, `cache_miss.reason:
side_input_unresolved`) and, for a project recipe, the project file and every
file it names (music, cues, brand and its logo and font, overlays, chapters,
the clips other than the one each item replaces), read again on every
`--watch` pass. A step that names no `{out}` and no `-o` of its own but reports an output
file (its default output: `metadata.py {in}` writes `<stem>_meta.mp4` beside the source) is
refused, `error.reason: step_writes_without_out`, and the batch stops at that item (the
later rows are `skipped: "recipe_refused"`): its file is not what the next step reads nor
what is delivered. A dry run says so with nothing written; a real run has written that one
file and names it. A step before the last that also writes side files beside its
intermediate (`caption.py --text`'s `.srt`) loses them with the item's work directory: a
`batch_side_file_not_delivered` skip names them. A Ctrl-C while the last step runs reports
a file it had already written at the final path as the row's `kept`. Use `--dry-run` to preview the plan. The recipe's
keys are `glob`, `steps`, `project`, `clip_key`, `output_dir`, `suffix` and `ext`; any
other key is refused before an item runs, with the nearest valid name when one is close, else
with the list of valid keys.
A recipe that runs `cut.py` rolls its calls up: each of those `results` rows carries
`cut_reencoded` (each call's `reencoded`) and `cut_reencode_reasons` (each
`reencode_reason` its calls named, once per call),
and the top level `cut_stream_copy` (`{calls, stream_copy, reencoded,
stream_copy_rate}`) and `cut_reencode_reasons` (counts per reason; `unknown` for a
re-encoded call cached by an earlier 2.x batch); both are `null`
when no `cut.py` step ran. Under `--dry-run` they count the calls' plans, and a planned stream
copy may still re-encode in a real run: each row then carries `cut_possible_reencode_reason`, every
`cut.py` call's `possible_reencode_reason`. A row a real run serves from the cache is served by the
dry run too (`cached: true`): its calls are what the run that stored it measured, and the summary
line counts them apart from the plans.

**`--jobs N` (1.17)** processes N files at once (threads: the work is
subprocess waiting). Capped at `min(N, cpu_count, 8)` — every item is itself an
ffmpeg that already threads across cores, so beyond a few concurrent encodes
the jobs contend and wall-clock stops improving while memory does not. A number
above the cap is clamped with a note, not refused, and both `jobs` and
`jobs_requested` are in the result. `--jobs auto` is `min(cpu_count, 4)`.

- **One timeout budget for the whole batch**, not one per item: `--timeout` is
  computed into a deadline once, no new item starts after it, and the run exits
  124 `kind: timeout` with the items that never started marked
  `"skipped": "timeout"`. That shared budget applies when a `--timeout` was
  actually given, or when `--jobs > 1` asked for the batch to be treated as one
  piece of work; the default sequential path with the default timeout is 1.16's
  behaviour exactly, where a long folder was never cut off part-way.
- **Determinism**: every item is written into its own slot in one list indexed
  by position in the sorted file list — cached hits included, which is what keeps
  the table in file order when the cache is only partially warm — and each item's
  log lines are buffered and flushed in file order, so the per-item table and the
  log read exactly as a serial run's whatever order the encodes finish in.
- **A failed item is a row, not a dead run**: a step that fails makes its row
  `ok: false` with `error: {step, tool, kind, message, code, reason, details,
  hint, exit_code}` taken from that step's own JSON document (a worker that raised:
  `exception` and its message), and the summary and the table are still printed.
  A recipe error that is the same for every item (a step script outside
  `scripts/`, no steps) is refused before any item runs.
- **`ok` is "every step completed"; `verified` is beside it**: a step that
  completed with `verified: false` (an export's loudness miss) leaves the row
  `ok: true`, `verified: false`, with `unverified: [{step, tool, failed}]`; the
  batch's own `verification` has one `item` step per row and a note names the
  unverified items. A row also carries its steps' `diagnostics` (tagged with `step`).
- **Ctrl-C** (or SIGTERM) stops the running steps and exits 130 (143)
  `kind: interrupted` with a row for every input: finished, `interrupted: true`
  (stopped while running) or `"skipped": "interrupted"` (not started), so `total`
  is the folder's count.
- **The cache serves an output only while it is the file the batch wrote**: an
  entry keeps the output's size and mtime, and an output replaced or edited since
  is processed again (`cache_miss: {reason: output_changed, expected, actual}` on
  the row, a `batch_cache_output_changed` warning; an entry from 2.10.11 or
  earlier has no such record and is processed again once, `entry_unverifiable`).
  A `.ffskill_cache.json` that does not parse is started empty with a
  `batch_cache_reset` warning and a line in `output_dir/.ffskill-audit.jsonl`.
- Each item's intermediates go in a new directory of its own under the work
  directory (`<workdir>/<index>-<random>/`), removed with them when the item
  ends, whatever the outcome (3.1.6, #415): step file names are stem-derived, so
  `clip.mp4` and `clip.mov` sharing a directory, or a rerun meeting an earlier
  run's files, were refused as someone else's. A step that names no `{out}`
  (`check.py`) passes its input on; when the last step writes nothing, the last
  file written is delivered as the item's output, under its own extension (`.mp4`
  for a video source) unless the recipe sets `ext`. A recipe in which no step names
  `{out}` (a QC pass: `check.py`/`probe.py` on every file) writes nothing: each
  row has `written: false` (`output` keeps its path string), a note says so, and `ok` follows the steps' exit codes.
  Final names that differ only in case are a
  collision (they are one file on macOS and Windows).
- `--watch` composes: each pass is parallel, passes are sequential. A pass processes a
  source only once it has settled: the same size and mtime as at the previous poll, or, the
  first time it is seen, last modified at least one interval ago. Until then its row is
  `"skipped": "settling"` (`ok: false`, not cached), so a file still being copied, downloaded
  or recorded into the folder is not delivered as a fraction of itself; a writer that pauses
  longer than the interval can still be read early, and the pass after it changes again
  processes it again. An output an earlier pass of the same watch delivered, unchanged since,
  is that pass's own and is replaced without `--overwrite`; one someone else replaced or edited,
  or one an earlier run left, is still refused (`output_exists`).
- A `project` recipe's relative paths (`clips[].src`, `audio.music`, `brand`, `captions.srt`,
  `overlays[].image`, `chapters`, ...) are read against the project file's directory, as
  `render.py` reads them: each item's copy of the project carries them absolute.

