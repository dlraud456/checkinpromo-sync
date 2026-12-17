# Script reference — Probe and cut

probe.py and cut.py in full: keyframe/stream-copy vs re-encode, --smart, --remove, word-timed cuts, VFR guard, beat snapping, audition clips. Open before cutting. `--help` on the script lists every flag.

### probe.py — inspect
```
probe.py INPUT... [--compact] [--field duration|video.fps|...] [--keyframes-near T[,T...] [--keyframe-window 5]]
```
`--keyframes-near` adds `keyframes`: for each time, the video keyframes within `--keyframe-window`
seconds, and the nearest of those at or before it (`before`) and at or after it (`after`; either is
`null` when none is within the window), in seconds from the file's start. These are where a stream copy can start, and where `cut.py --smart` stops re-encoding.
JSON with `duration`, `video{codec,width,height,fps,pix_fmt,color_space,rotation,variable_frame_rate_suspected,hdr,hdr_signal,bt2020_or_hdr,hdr_format,start_time}`
(`hdr`, and `hdr_signal` equal to it, is true only for a PQ / HLG transfer or Dolby Vision -- since 2.0;
`bt2020_or_hdr` also counts BT.2020 primaries on an SDR transfer, which `hdr_format` names "BT.2020 SDR"),
`audio{codec,channels,sample_rate,start_time}` (`start_time`: where the stream starts on the file's
own clock, `null` when unknown). `--compact` gives one line per file. `--field` prints one line
per file: a string as itself and any other value as JSON (`true`, `{"codec": ...}`), an empty
line for a field that is not there; with `--json` every line is JSON (a string quoted, a
missing field `null`).

### cut.py — cut / join segments
```
cut.py INPUT [--start T] [--end T | --duration T] [--segments A-B,C-D,... | --remove A-B,C-D,...] [--accurate | --smart] [--declick-ms 20 | --no-declick] [--edit-list | --no-edit-list] [--keep-hevc | --no-keep-hevc] [--vfr-guard sampled|average|off] [-o OUT]
cut.py INPUT --start T --end T --snap beats [--snap-tolerance 0.12] [--snap-source FILE] [--min-confidence 0.5]
cut.py INPUT --words words.json --word-segments 0-4,7-12 [--onset-search S] [--margin S] [--margin-lead S] [--margin-tail S]
cut.py INPUT --segments A-B,C-D [--audition DIR [--audition-seconds 2]]   # also a small clip of each join, cut from the written cut
```
Times accept `12.5`, `1:30`, `00:01:30.250`. Default is `-c copy` (snaps to
keyframes, instant, lossless); if the snapped result deviates more than
`--tolerance` (0.5 s) from the request, that segment is re-encoded automatically
(CRF 18: x264, or x265 Main10 with the source's own tags for an HDR or BT.2020 source;
an SDR HEVC source (not BT.2020: that keeps its Main10 line and colour tags) stays HEVC as x265 8-bit BT.709, on VideoToolbox or NVENC under `--hw`,
by default since 3.0.0 (`--keep-hevc`; `--no-keep-hevc` uses x264 as 2.x did);
`--codec` overrides all of them). `--accurate` always re-encodes; `--tolerance -1` never does for a keyframe snap
(a `--segments` join of open-GOP video, one whose later B-frame `.mp4`/`.mov` segment starts
between keyframes, or one that fails its check, still re-cuts).
A still picture is refused (`kind: input`): it has no length to cut, and `insert.py` makes a clip of it.
Multiple segments are concatenated in the order given. `--remove A-B,...` (2.24) is the inverse: the ranges are dropped (overlaps merged, clamped to the file) and what is left is cut as `--segments` would cut it; a leftover shorter than one frame is not kept, nor (to a video output) one that holds less than one frame of picture, such as sound that runs past the last frame (a note names it), and a removal that leaves nothing is refused. It does not combine with `--segments`, `--start` (even `--start 0`), `--end`, `--duration` or `--snap beats` (a snapped edge could move into a dropped range). Since 2.17.2 every join the re-encode makes fades the sound for `--declick-ms` (20 ms) on each side, so butted cuts do not click; `--no-declick` butts them as before, and a stream-copy join (sound copied) is not faded. The result reports `declick_ms` (null when there was no re-encoded join). stderr reports whether
the result was "lossless stream copy" or "re-encoded"; when the snap forced a
re-encode, the result's `lossless_alternative` names the nearest keyframe
`--start` that would stream-copy instead, so the trade can be offered.
A single `.mp4`/`.mov` stream copy keeps its MP4 edit list by default since
3.0.0 (`--edit-list`), so the picture starts at `--start`; `--no-edit-list`
shifts its timestamps to zero instead (`-avoid_negative_ts make_zero`, 2.x's
default), so the picture starts at the keyframe. With the edit list: `edit_list` and `stored_preroll_seconds` say so, `notes` warns that a
player which ignores edit lists shows the pre-roll, and the copy's length is
judged by its video (a copy that starts where asked but ends past `--tolerance`
re-encodes without offering another `--start`). `av_start_skew_seconds` is
audio start minus video start; a stream copy gets a note when it is more than
max(2 frames, 0.1 s) away from the source's own offset where the picture starts
(the keyframe the copy began from; `--start` with an edit list). It is
reported, not repaired. `-ss`/`-t` are passed to the microsecond; `--accurate`
seeks a second early and trims on the output side, so frames just before a
keyframe are kept. An `--accurate` re-encode of a video does not pass
`-avoid_negative_ts make_zero`, which shifted the picture by the AAC priming
(about 21 ms, more when a B-frame decode time is negative) while the sound
stayed at 0, and `fit.py --fps` then changed the frame count. A start that
lands on a frame leaves that frame at time 0. A start between frames begins on
the next source frame and may keep up to one frame of timestamp. A `.mp4`/`.mov`
edit list hides the priming. A source whose audio starts after its picture keeps
that offset. An audio-only `--accurate` cut
still uses `make_zero`; that priming is what `precision: codec_frame` counts
in the length, and it pads a sound that starts after `--start` with silence. A stream copy to an audio output
cannot: it starts at the sound's first packet, and an `audio_lead_dropped` warning (`{seconds,
segments}`) says how much silence it left out (from one frame of the picture on). Since 3.0.0 `keyframe_snapped` equals `start_snapped` (2.x: true
for every stream copy, `precision` `packet`); `start_snapped` is measured: true when a copied picture starts more
than a frame from `--start`, or when its start could not be measured (an unknown start is
never claimed exact); `null` under `--dry-run`.
`--smart` is the keyframe-aware cut for H.264. A cut point between keyframes is re-encoded only
from that point to the next keyframe (and, at the end, from the last keyframe to the end point);
the whole GOPs between are stream-copied. The re-encoded parts are encoded with libx264 matched to
the source stream: profile, level, pixel format, reorder depth (B-frames), frame size, SAR and
colour tags. Every part is written as MPEG-TS, so each keyframe carries its own SPS/PPS and the
decoder switches parameter sets at every join. The parts are joined with the concat demuxer, each
with its exact length stated, and the output keeps the source's time base. The sound is cut from
the source on the same frame grid and encoded once (AAC).

Before it is moved into place, the result is checked:
- the frame count, and one frame per frame duration (no gap, no repeat);
- every copied packet against the source's (MD5 with the parameter-set and delimiter NAL units
  removed);
- framemd5 of every re-encoded part against the same frames decoded from the output, and of the
  first 300 frames of each copied part against the source's;
- the output's stream parameters and time base against the source's.

These are reported in `smart.checks` and as `smart_*` verification steps, and `mode` is `smart`.
When the source cannot be matched, the result is `mode: accurate`, `reencode_reason` holds
`smart_fallback` and `smart: {applied: false, reason, reason_code}`. This happens for:
- a source that is not H.264 8-bit 4:2:0 in Baseline/Main/High;
- an interlaced, variable-rate or HDR source;
- an open GOP at a copy boundary;
- a picture that starts after its sound at a segment's start, or more than 32 segments with sound;
- an ffmpeg write that fails (x264 cannot make the matched High profile at `--quality 0`);
- an output other than `.mp4`/`.mov`/`.m4v`/`.mkv`;
- any check failing.

`--smart` with `--accurate` is refused. `probe.py --keyframes-near T` lists the keyframes around a
time.
`reencode_reason` lists every cause of a re-encode (`requested`, `codec`, `vfr`,
`vfr_inconclusive`, `pcm_container`, `copy_failed`, `stream_lost`, `tolerance`, `concat_fallback`,
`smart`, `smart_fallback`); under `--dry-run`, which does not write or measure the output cut (a `--segments` dry run reads the source's packets), `possible_reencode_reason`
lists the ones a real run may still add to a plan of `mode: copy` or `smart` (`tolerance`: where a
copy lands is measured only from the written file), and a `notes` line says so;
`--segments` adds `segment_precision`; `precision` and `least_exact_precision` are the least exact one
(since 3.0.0; 2.x's `precision` was the whole run's, `packet` only when nothing re-encoded).
A `--segments` video copy join adds `join_check` (`packets`, `expected_packets`,
`max_step_seconds`, `audio_offset_ms` per part, `audio_parts_checked`, `ok`: the
written file measured against the source) and `segment_end_snap_seconds` (where
each part's end moved to its keyframe).

**`--audition DIR` (#581)** writes, after the cut, a clip of each join cut from the written file (so a
stream copy's join is heard at the keyframes it landed on, a re-encode's on the frame) and
`DIR/index.json`: silence.py's document (`references/scripts-silence-join.md`), plus `path` (the cut's `mode`), `made_from` and the
clips' `commands`; `source_in` is where the next part begins on the source (its keyframe for a copy).
It needs two or more ranges and an existing `DIR`; a dry run writes nothing.

**Word-timed cuts (`--words`, `--word-segments`, #449).** `--word-segments 0-4,7-12` keeps inclusive
0-based word-index ranges of a whisper JSON (every word needs a timing: the indices count them all),
joined in order with `--declick-ms` like `--segments`, which it does not combine with. A range runs
from its first word's start less `--margin-lead` to its last word's end plus `--margin-tail`
(`--margin` is both; no default, so no margin unless asked), the start rounded down and the end up
to the source's frame grid; two ranges the margins make overlap meet at the middle. `--onset-search S`
looks `S` seconds either side of a start for where the sound rises (5 ms blocks: a 15 dB rise that
holds 30 ms, the one nearest the transcript time, never earlier than the previous word's midpoint)
and cuts from that: engines time a word after a pause early as often as late. With no rise there it
says `measured: null` and the transcript time stands. `word_segments` lists each range's words and
text, the transcript's times, the onset (`transcript`, `measured` or `reason`) and `cut`; a dry run
measures and writes nothing. `silence.py --margin-lead/--margin-tail` and `--sentence-*` already cut
dead air with a lead and a tail of their own.

**VFR guard (`--vfr-guard`).** `sampled` (default since 3.0.0): `cut.py` samples
the packet timestamps before every copy (up to five 6 s windows; no decoding) into
`vfr_check` (`measured`: `sampled_cfr`, `vfr` or `inconclusive`, plus `guard`) and
re-encodes only on `vfr` / `inconclusive` (reasons `vfr` / `vfr_inconclusive`), so a
phone clip at 29.98 against a nominal 30 copies. `average` (2.x's default): a source
whose nominal and average frame rates differ (`variable_frame_rate_suspected`)
re-encodes as `--accurate` (reason `vfr`), and is then sampled into `vfr_check`; a
`sampled_cfr` there adds a note naming `--vfr-guard sampled`. `off` samples and
keeps the copy with a note.
Irregular timing between the windows is not seen; `--accurate` is always available.

A source with no B-frames (iPhone "Most Compatible" H.264) cuts its parts as
every 2.x release did: from the keyframe at (or before) each start to the end
asked for, each part within `--tolerance`. A stream copy of video is also checked against the span its keyframes allow
(`copy_span`, #620): `snapped_segments` is `[[in, out], ...]`, where each copy can land (the
keyframe it begins at, the end keyframe or the requested end), and the written length is held to the sum of
those spans within one frame plus the source's reorder depth per part, not to `--tolerance`. A copy whose
in or out sits more than 0.25 s from the request adds the warning `copy_drift_large`. A multi-segment
copy also checks the written total against the request (`cut_total_duration`): its tolerance is the
smaller of `--tolerance` and the requested length, with a floor of one frame. A miss keeps the written copy with `verified: false` and a note
that suggests `--accurate`. On B-frame video a copied
`.mp4`/`.mov` part runs from the keyframe at (or before) its start to the first
keyframe at or after its end (never an earlier one), each end within
`--tolerance`, so the join is the source's own frames with no gaps; a later
segment that starts between keyframes there is re-cut (its hidden pre-roll
cannot cross a join). A source with **open GOPs** (x265's default, iPhone "High
Efficiency" HEVC) cannot be copied exactly across a join and is re-cut
(`concat_fallback`, named in `notes`). Every copy join is measured after it is
written (`join_check`): the frame count, each step at a join against the step
its parts predict, and each part's sound against its picture (audio packets
matched to the source; more than 5 ms off fails, a part with no unique match
is unmeasured). One that fails is re-cut. Only windows around the segments
(about 10 s each side, widened as needed) are read from the source, so a long
source costs what its segments do.
The parts are joined by stream copy only when they all copied and match: the
same streams with the same codec parameters, rotation, colour tags and
extradata. Otherwise every segment is **re-cut from
the source** into one re-encode (`concat_fallback`): frame-exact boundaries, the
audio's offset from the video kept, subtitles dropped and reported, and at most
32 segments per ffmpeg call. A segment shorter than one video frame is refused.
With `--accurate` the segments are always cut that way, in one encode (a part
encoded on its own ran an AAC frame past its picture, leaving a hole at every
join). A segment other than the last that runs past the end of the video is
ended with the video when it runs less than a frame past it, and otherwise keeps
its sound with the last frame held -- which forces the re-cut (`concat_fallback`,
named in `notes`). The last segment keeps the source's own sound-only tail.

**`--snap beats` (1.17)** moves each in/out point to the nearest *measured*
beat within `--snap-tolerance` seconds (default 0.12, about a quarter of a beat
at 120 BPM). The grid comes from the input's own audio, or from
`--snap-source` — either a `scenes.py --beats --json` document (no second
decode) or a separate music file. The snap happens *before* the
keyframe/tolerance decision, so lossless-vs-accurate is judged on where the cut
actually lands.

"Measured" is exact: the only points a cut may move onto are the
`supported_beats` — the grid points a measured onset actually marks — never the
full regular grid, which by construction runs on through a passage with no music
in it. A cut asked for inside that passage stays where it was asked for, and
`snap.grid` is `"supported"` with `snap.grid_points` saying how many there were.
`--min-confidence` must be greater than 0: at 0 every grid is "reliable",
including one measured from noise.

The number of in/out points never changes: a point with no beat inside the
tolerance is returned unchanged, and no point is ever invented. Three
`kind: input` refusals, nothing written:

- confidence below `--min-confidence` → *"no reliable beat grid in this audio
  (confidence 0.21, needs 0.5): cutting to invented beats would move your in/out
  points to times nothing in the audio supports. Re-run with `--snap none`, or
  pass `--snap-source` from a music bed."*
- no audio stream → names `--snap none`.
- no in/out point at all (a whole-file copy) → there is nothing to snap, and
  this tool never proposes cuts of its own.

Result: `snap.mode`, `snap.tolerance`, `snap.confidence`, `snap.tempo_bpm`,
`snap.moved` (one row per point, with `from`/`to`/`delta`/`snapped`),
`snap.snapped`, `snap.unchanged`, `snap.grid`, `snap.grid_points`, and
`snap.source` (`"measured"` or the path). In a `render.py` result, `snap.clips`
carries one entry per snapped clip with `clip` naming its index, and the first
entry's keys are repeated at the top level for a single-clip project. A clip
served from `--cache` was snapped when it was first rendered, and says so
(`source: "cache"`) rather than reporting `snap: null`. A `--snap-source`
document that does
not carry `beat_grid.supported_beats` (one written before 1.17) is refused
rather than treated as if every grid point were supported, as is one whose
`tempo_bpm` is null while it lists beats.
`render.py` forwards a project's `"snap": {"to": "beats", ...}` (project-wide
or per clip) to this flag and reports what came back.

