# ffmpeg-skill contract: JSON output keys by tool

Detail file for `contract.md`. Open it when a caller reads a specific per-tool `--json` key. The common
semantics are below; the exhaustive per-tool catalogue lives in the detail files at the end, grouped by
tool, each keeping the release a key was added in. Keys are additive by release unless a row says
otherwise, and a repeated name (`silent`, `tracks`, `notes`, `outputs`) is a distinct key per tool.

## JSON output

`wrote` is the document's first line after `status` when a media file was written: its length, `(ASKED N s: M s
longer|shorter)` when that misses `expected_duration` by more than 40 ms, the frame and rate, and
whether it holds picture and sound. It restates measured fields for a reader of the top of the
document; a program reads `probe` and `duration_error_ms`.

The common result writer computes `verified` from the output probe or an equivalent
artifact check and requires every verification step to pass. `lossless` is true
only when a successful FFmpeg stream-copy write can be traced to the current
output and the run recorded no re-encode. Stream copy can still trim the timeline,
change metadata or drop tracks.

Under `--dry-run`, both flags are false. Top-level output measurements such as
`output_duration`, width and height are absent or null until measured. Timing
targets such as `expected_duration` and measurements of existing inputs remain available.
`probe.py` reports null for facts about a pending input.

Non-finite numbers never reach a `--json` document (2.2.6): every tool prints through one
writer that turns `-inf` / `inf` into the strings `"-inf"` / `"inf"` (the spelling
`loudness.py` already used for a silent input) and NaN into `null`, then serialises with
`allow_nan=False`, so a strict JSON parser reads every document. A silent file's loudness is
therefore `"lufs": "-inf"`, never `-Infinity`.

## Reading a result

- `verified` covers only the properties a tool measured. A report that passes the verdict on must pass
  the tool's `unverified` list with it (common detail file).
- A verification step with `ok: false` carries `attribution: unresolved` until a tool knows whether the
  artifact, the reference, the measuring instrument or the expected value's provenance is at fault. Do
  not re-run on an unresolved failure: a re-run can hide which one it was.
- Measuring steps co-report `property`, `expected`, `measured`, `delta`, `tolerance` and `provenance`
  (`specification`, `user_specified`, `independent_measurement` or `input_premeasurement`), so a caller
  can tell what was measured against what, how far, and where the expected value came from.
- `preview: true` means `--fast` made the output a preview, not a final. Two runs whose `encode` block
  differs drifted in codec, CRF, preset, hardware use or policy.
- Silence is reported, never hidden: `audio.py`, `join.py` and `waveform.py` each name silent tracks or
  inputs against `--silence-threshold` (default -50 dBFS), and a silent export's loudness note says so
  instead of recommending `loudness.py`. Exact shapes are in the audio, cut/join and caption detail files.

## Where each key lives

- **Audio and loudness** (`audio.py`, `loudness.py`, MCP `audio`): `silent`, `audio` (mix, `duck`,
  `timing`, `channel`, `sample_rate`, `music_start`, `effects_start`), `gain_envelope`, `limiter`,
  `bands`, `stereo_width`, `decode_passes`, `eq`, `eq_curve`, `pan`, `tracks`, `versions`, `measured`,
  `targets`.
- **Captions, scenes, silence, sync** (`caption.py`, `metadata.py`, `waveform.py`, `scenes.py`,
  `silence.py`, `sync.py`, `multicam.py`): `caption` and its fit-size siblings, `tracks`,
  `subtitle_tracks`, `auto_chapters`, `audiogram`, `waveforms`, `planned_waveforms`, `beats`,
  `beat_grid`, `find`, `filler`, `removed_seconds_total`,
  `cues_burned`, `cues_outside`, `text_unchanged`, `shots`, `audio_peaks_db`, `speech`, `speech_aware`,
  `sources`, `switch_mode`, `min_shot`, `silent`, `transcription`, `margins`, `silence_positions`,
  `sentence`, `silence_kinds`, `silence_breakdown`, `timemap`, `cut_points`, `cut_warnings`,
  `drift_skipped_reason`, `ass_shifted`, `ass_unshifted`, `ass_malformed`,
  `matched_untimed`, `matched_too_long`.
- **Cut, join, probe** (`cut.py`, `join.py`, `probe.py`): `snap`, `silent`, `short_segments`,
  `duplicates`, `reencode_reason`, `segment_precision`, `least_exact_precision`, `start_snapped`,
  `snapped_segments`, `copy_drift_large`, `possible_reencode_reason`, `edit_list`,
  `stored_preroll_seconds`, `av_start_skew_seconds`, `vfr_check`, `join_check`,
  `segment_end_snap_seconds`, `smart`, `audio_substituted`, `inputs_duration`, `transition_shortening`,
  `frame_rate`, `clip_frames`, `transition_frames`, `audio_lead_seconds`, `audio_lag_seconds`,
  `video.start_time`, `audio.start_time`, `probe.start_time`, `probe.stream_counts`,
  `probe.video.tagged_duration`, `probe.timecode`, `keyframes`, and the `streams`,
  `stream_lengths`, `decode` and `copy_span` verification steps.
- **Render and batch** (`render.py`, `batch.py`): `jobs`, `wall_seconds`, `timed_out`, `timeline`,
  `templates`, `cache`, `render_path`, `render_path_reason`, `intermediate_preset`, forwarded `caption`,
  `caption_srt`, `compare_project`, `kept`, `cut_possible_reencode_reason`, `cut_reencode_reasons`.
- **Export and visual** (`export.py`, `color.py`, `fit.py`, `loop.py`, `look.py`, `check.py`,
  `overlay.py`, `graphics.py`, `background.py`, `cropdetect.py`, `grid.py`): `non_av_streams`,
  `dropped_non_av_streams`, `alpha_mode`, `alpha_codec`, `alpha_dropped`, `outputs`, `sequence`,
  `manifest`, `key`, `fill_sha256`, `boomerang`, `crossfade`, `seam`, `sdr_path`, `legalize`, `levels`,
  `guides`, `comparisons`, `picture`, `stage_pictures`, `crop_check`, `review_points`, `placement`,
  `zoom`, `motion_centre`, `font_used`, `windows`, `windows_failed`, and `check.py`'s informational
  `channels`, `chapters` and `subtitles` rows.
- **Common** (every re-encoding or writing tool): `encode`, `preview`, `encoder`, `hw`, verification
  co-reporting, `attribution`, `unverified`, the shared true-peak `tolerance.tp` (0.1 dB), and classified
  ffmpeg failures (`error.reason`, `hint`).

## Detail Files

- `~/workspace/custom-skills/ffmpeg-skill/docs/contract-json-keys-audio.md` — `audio.py`/`loudness.py`
  keys in full: silent tracks, mix/`duck`/`timing`, gain envelope, limiter, EQ, pan, bands, extra
  tracks, loudness versions, MCP `voice`. Open with `muse.read` when reading one of those keys.
- `~/workspace/custom-skills/ffmpeg-skill/docs/contract-json-keys-caption-silence.md` — caption,
  metadata, waveform, scenes, silence, sync and multicam keys, plus transcription refusals. Open with
  `muse.read` when reading one of those keys.
- `~/workspace/custom-skills/ffmpeg-skill/docs/contract-json-keys-cut-join.md` — cut, join and probe
  keys: precision and re-encode reasons, snapped segments, edit lists, VFR/join checks, stream
  verification steps, probe times and timecode. Open with `muse.read` when reading one of those keys.
- `~/workspace/custom-skills/ffmpeg-skill/docs/contract-json-keys-render-batch.md` — render and batch
  keys: timeline, templates, cache, fused/staged path, `caption_srt`, project comparison, batch
  parallelism and cut reporting. Open with `muse.read` when reading one of those keys.
- `~/workspace/custom-skills/ffmpeg-skill/docs/contract-json-keys-export-visual.md` — export and visual
  keys: alpha, sequences, key/fill, non-AV streams, picture/crop/zoom/placement, legal levels,
  `font_used`. Open with `muse.read` when reading one of those keys.
- `~/workspace/custom-skills/ffmpeg-skill/docs/contract-json-keys-common.md` — cross-tool keys:
  verification co-reporting, `attribution`, `unverified`, `encode`/`preview`, `encoder`/`hw`, true-peak
  tolerance, classified ffmpeg failures. Open with `muse.read` when reading one of those keys.
