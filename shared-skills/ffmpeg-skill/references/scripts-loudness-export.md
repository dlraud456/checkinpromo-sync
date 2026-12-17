# Script reference — Loudness and export

loudness.py (two-pass normalisation, versions, band/stereo measurement), export.py delivery presets (alpha/key-fill/PNG sequence, repair, max-mb, normalize) and proxy.py. Open before loudness or delivery export. `--help` on the script lists every flag.

### loudness.py — EBU R128 normalisation
```
loudness.py INPUT [-I -14] [--tp -1] [--lra 11] [--measure-only] [-o OUT]
loudness.py INPUT --versions=streaming,ebu-r128,broadcast-jp[,-16/-1.5] [--lra 11]
loudness.py INPUT --measure-only [--bands octave|third_octave [--per-channel]] [--stereo-width] [--start T] [--end T]   # #805
```
`--versions` writes one file per target from the one master, each a full
two-pass normalisation measured after: `streaming` (-14 LUFS / -1 dBTP),
`ebu-r128` (-23 / -1), `broadcast-jp` (-24 LKFS / -1, ARIB TR-B32), or any
`LUFS/TP` pair (write `--versions=...` when the list starts with a `-`). Files are `<name>_loudnorm_<target>.<ext>` (`-o` is refused);
the result's `versions` lists each target, file and measurement, its
verification steps carry a `version` key, and `verified` holds only when every
version met its own target. An empty list (`--versions=`) is refused, and so is a `--plan` path
that is one of the version files.

For Japanese broadcast audio, take the output path from the `broadcast-jp` entry in
`versions` and run `check.py FILE --platform broadcast --lufs -24 --tp -1 --json`.
The explicit target matters: the broadcast platform defaults to EBU −23 LUFS.
Read the loudness and true-peak rows separately. The tool accepts −24 LKFS ±1 LU
and a −1 dBTP ceiling with +0.1 dB measurement tolerance. A clip shorter than one
400 ms gating block may have a measurable peak and no integrated measurement.
An audio-only master can meet both audio requirements while failing video requirements.
`--lra N` is the loudness-range target in LU (default 11): lower it to squeeze a
wide-dynamic mix into a phone speaker, raise it to leave a film mix alone.
`--json` reports the measured range on both sides — `measured.input_lra` for the
input, `result.input_lra` for the written file, with `targets` echoing the
requested lufs / tp / lra.

Two-pass `loudnorm`: measure, then apply with measured values (linear mode when
the true-peak ceiling allows). An audio output of a source whose sound starts after its picture
holds that lead as silence, so the sound keeps its place (as in `audio.py` and `cut.py --accurate`). A video output
stream-copies the picture and carries subtitle/data tracks where supported (`dropped_non_av_streams` reports a track the container refused).
Audio-only outputs such as `.mka` keep the sound. Audio becomes AAC in
video containers or the codec matching the extension (.wav, .aif/.aiff, .caf → PCM, .flac/.mka → FLAC, .mp3).
The written file is measured again: a lossy encoder can push peaks past the
ceiling loudnorm held (ffmpeg's AAC at 192k turned one transient from -2.4 to
+3.7 dBFS). When it does, the tool re-encodes -- first at 256k then 320k if you
did not pass `--audio-bitrate` (an `.m4a`/`.aac` output starts at its 256k, so only 320k is
left), then with the loudnorm ceiling lowered by the overshoot -- until the file itself meets
`--tp`. A pinned `--audio-bitrate` reaches an audio output's codec as well as a video
container's AAC (through 3.8.8 an `.m4a` was 256k whatever was asked, and its retries too);
`.wav`/`.flac`/`.aif`/`.aiff`/`.caf`/`.mka` refuse it. `result` reports
`tp_ceiling_used`, `audio_bitrate_used`, `encodes`, and a `note` when the
integrated loudness ended more than 1 LU from the target because of it.

**`--measure-only --bands GRID --stereo-width` (#805)** add the average level per fixed band and the
stereo width to the measurement, beside the unchanged `measured`. `bands` is `{grid, weighting, unit,
window, gate, levels, per_channel, method, decode_passes, notes}`: `levels` is `[{centre_hz, low_hz,
high_hz, level_db}]` for the `octave` (31.5 Hz..16 kHz) or `third_octave` (ISO 266, 25 Hz..20 kHz)
grid. The centres are the nominal ones; the edges are the exact base-2 ones around 1 kHz, as
used. `level_db` is unweighted dBFS, the RMS of the band (a full-scale sine is -3.01), the mean power
of the blocks the gate keeps through an 8th-order Butterworth band-pass (-3 dB at the edges, 0 dB at
the centre) computed in the tool; a steady tone at -20 dBFS reads -23 in its band and 30 dB or more
less two bands away. The gate is on the whole sound's block power: absolute -70 dBFS, then 20 dB
under the mean of what passed (`gate`: `threshold_dbfs`, `blocks_used`, `blocks_total`, `block_seconds`
of 0.05 s, longer for a window over 5 minutes), so silence does not pull the average down, and a part
more than 20 dB under the rest is left out too. A level that no block could give is `null` and `notes`
says `not measured: ...` (silent, or shorter than one block); a band whose upper edge is not below
Nyquist is left out and named in `notes`. `--start`/`--end` (seconds or mm:ss from the sound's first
sample) pick the window; `window` is what was measured, to a whole block. `--per-channel` adds
`per_channel: [{channel, levels}]`. `--stereo-width` adds `stereo_width: {correlation,
side_to_mid_db, gate_threshold_dbfs, window, method, decode_passes}` over the same gated blocks:
the L/R correlation (zero lag, the mean not removed) and 10 log10 of side energy over mid energy;
a ratio beyond 120 dB either way is held at 120 with a `note`; anything but two channels is `null`
with a `note`. The bands and the width come from one decode (`decode_passes: 1`); the `measured`
loudnorm pass is a second, so a run with both reads the file twice. The other flags are refused
without `--measure-only` and a window without `--bands` or `--stereo-width`.

### export.py — delivery presets
```
export.py INPUT --preset youtube|youtube4k|reels|tiktok|shorts|linkedin|facebook|x|youtube-hdr|youtube-av1|prores|dnxhr-lb|dnxhr-sq|dnxhr-hq|dnxhr-hqx|dnxhr-444|prores4444|prores4444xq|qtrle|vp9-alpha|hap-alpha|png-sequence|key-fill|h265|gif|copy
                [--fit pad|crop] [--no-scale] [--allow-long] [--crf N | --max-mb MB] [--normalize | --no-normalize] [-o OUT]
export.py INPUT --preset copy --repair [-o OUT]
export.py --list
```
A still picture is refused (`kind: input`) by every preset: a delivery has a length, and
`insert.py` makes a clip of it.
Presets with a fixed width and height report `picture` after a real scaled export. It
describes the foreground rectangle and crop using the same fields as `fit.py`. It is
absent with `--no-scale` or under `--dry-run`. Inspect the written frame to judge framing.
Editing masters (`prores`, `dnxhr-lb/sq/hq/hqx/444`, and the alpha presets) keep the source's size,
rate and colour tags and read the written codec and profile back (`codec` verification step).
The alpha presets `prores4444`, `prores4444xq` (16-bit alpha), `qtrle`, `vp9-alpha` (WebM, Opus)
`hap-alpha` (an ffmpeg built with snappy; width and height multiples of 4) and `png-sequence` refuse a source
without alpha, take `--alpha-mode straight|premultiplied` (default straight, reported as
`alpha_mode`), and compare the mean alpha of each written frame with the source's, frame by frame
on 64x36 copies, each within 2 of 255 (a region smaller than the copy's pixels can lose its alpha
unseen; `alpha` step; a different frame count falls back to the mean and the most transparent frame,
`comparison.paired: false`). `png-sequence` (#841) writes every frame as `<stem>_000001.png` ... into a new folder
(`-o` names the folder, which must not exist or be empty; default `<stem>_png-sequence`), RGBA, or `rgba64be` for a
source deeper than 8 bits, with `manifest.json` beside the frames (`frames`, `rate`, `start_timecode`, `pix_fmt`, `width`,
`height`, `files: [{name, sha256}]`); no sound. ffmpeg writes into a hidden sibling folder the run made and the folder is
moved into place after the check (the `frames` step: the count against the source's, beside `alpha`); the result has
`outputs: [folder]`, `sequence` and `manifest`, and top-level `output` is null. A VP9 source is decoded with libvpx-vp9 (the
native decoder drops the alpha); a dry run decides from the pixel format and a VP9 stream's
`alpha_mode` tag without decoding. Under `--hw` these presets stay on the CPU (VideoToolbox's ProRes
is 422 HQ, with no alpha), and a note says so. EXR image sequences are not written by `export.py`.
`--preset key-fill` writes a switcher's key/fill pair from an alpha source in one run: the fill
(`-o`, the colour; `--alpha-mode premultiplied` premultiplies it) and the key (`<out stem>_key.mov`,
the alpha as a luma matte: alpha 255 is video white, 0 black), both ProRes 422 HQ with the source's
start timecode. It checks both have the same size, frame count, rate and video length (`key_fill_pair`)
and the key's level against the source's alpha over every frame (`key_level`), and reports both
SHA-256 hashes (`fill_sha256`, `key.sha256`). Both paths are guarded like `-o` (not the input, not
an existing file without `--overwrite`, written through a temp file); the source's subtitle/data
streams are not written (`non_av_streams.dropped`, `reason: key_fill`); `--max-mb` is refused.
`--repair` (2.24, `--preset copy` only) remuxes a damaged file: timestamps are regenerated
(`-fflags +genpts`), packets flagged corrupt are dropped (`+discardcorrupt`), demuxing goes on past
errors (`-err_detect ignore_err`) and negative timestamps are shifted to zero. The input is read,
never written. Both files are decoded once at `-v warning` and the lines counted:
`repair: {before, after}`, each `{timestamp_warnings, decode_errors}`, and a `repair` verification
step that fails when the output has more timestamp warnings than the input (decode errors are log
lines whose count changes with the container, so they are reported, not compared). A remux cannot
rebuild a damaged frame, so decode errors that remain are a `repair_incomplete` warning and a `notes` line (a
re-encoding preset decodes past them).
`--max-mb MB` (2.24) fits the file under MB MiB: the preset's x264 line gets the video bitrate the
running time leaves after the preset's audio bitrate (97% of the budget; the rest is container
overhead) in place of its CRF, and the encode runs in two passes. The written size is measured: a
`file_size` verification step. If the encoder overshoots, the export exits nonzero and
retains the file with a `size_over_limit` warning. Refused for a preset that does not encode
with x264 (and under `--hw`), with `--crf`,
for a source with no duration, and when the budget leaves under 100 kb/s for the picture.
Scales into the preset frame (pad by default), tags BT.709 (a BT.601-matrix or RGB source is converted to it, as by every re-encode), sets `+faststart`,
trims to the table's platform maximums (Reels 90 s, X 140 s; the table's as of its date, and
platforms change them) unless `--allow-long`, and says
so: `trimmed: {from, to}` and a `notes` line. For every platform preset (youtube, youtube4k, youtube-hdr, youtube-av1, reels, tiktok,
shorts, linkedin, facebook, x) the written file is measured and, since 4.0.0,
a usable measurement outside the platform's LUFS / true-peak spec runs
`loudness.py` on it by default (audio re-encoded, video copied;
`loudness.normalized: true`), so a platform export is one command instead of
export, loudness, export again. That pass can still leave the file outside the
spec (`loudness_outside_spec` beside `normalized: true`), and silent sound is
not corrected (`silent: true`); `loudness.ok` and `verified` say what was
achieved. `--no-normalize` keeps 3.x's behaviour: the
level is measured and only reported, the result's `loudness` (and a `notes`
line) naming the `loudness.py` call that fixes it; `--normalize` is still accepted. A
measurement that cannot be read is `loudness.measured: false` (values null) with
a failing `{step: loudness, ok: false, reason: not_measured}` and a
`loudness_not_measured` warning, so the export is `verified: false` rather than
unchecked. When a platform export returns `loudness`, `normalized: false` means the
export did not apply a correction pass. The human-readable measurement also states
whether export applied correction. For a vertical crop, run the Reels,
TikTok or Shorts preset to reach that platform's explicit frame size.

Subtitle and data streams (a soft-subtitle track muxed upstream, a camera's timecode) are kept
when the container can hold them: copied as they are, or a text track converted to the
container's own (mov_text in .mp4/.mov, SubRip in .mkv). A platform trim cuts the track at the
same point as the picture. A data stream the container refuses is dropped on its own retry, so
the subtitles are not lost with it (`non_av_streams_dropped` fallback). `non_av_streams: {kept,
dropped}` lists each source stream with its codec, its `output_codec` or the `reason` it was
dropped (`write_failed`, `gif`, `not_in_output`), read back from the written file; `dropped_non_av_streams`
is true when any was dropped, with a `notes` line. A GIF holds none. When the source has such a
stream, the picture and the sound are mapped explicitly: the first video stream that is not a
cover picture and the first audio stream, the ones `probe` describes.

Since 1.14 each social destination is its own preset rather than an alias: `tiktok`
(1080x1920, max 600 s), `shorts` (1080x1920, max 180 s), `reels` (1080x1920, max 90 s),
`linkedin` (1080x1080), `facebook` (1920x1080), each with its platform's loudness spec from the
same table `check.py` reads, so `--normalize` and the check agree. `youtube-hdr` writes HEVC
Main10 keeping the source's own HDR10/HLG tags and refuses an SDR source (`kind: input`, hinting
at `--preset youtube`) rather than labelling SDR as HDR; `youtube-av1` encodes AV1 with
SVT-AV1 (libaom fallback) and refuses with `kind: missing_tool` on an ffmpeg built with
neither.

### proxy.py — low-bitrate proxy for analysis/preview
```
proxy.py INPUT [--width W | --scale F] [--quality N] [--fps N] [--no-audio] [-o OUT]
```
Not a delivery preset: resizes to `--width` (default 640) or by `--scale`
factor, never wider than the source and never under 2 px (a `notes` line says
when either caps the width asked), re-encodes at a proxy-grade `--quality` (default 30) with the fastest
x264/x265 preset, keeps the source's own dynamic range (HDR stays HDR;
run `color.py --to-sdr` first if SDR is wanted) and keeps a subtitle/data
track when the container can hold it (`dropped_non_av_streams`). Only executes the spec
given — does not decide which asset to proxy or what for.
