# ffmpeg-skill contract: JSON keys — audio and loudness

Detail file for `contract-json-keys.md`. Open it when a caller reads one of these keys: `audio.py` and `loudness.py` result keys: silent-track reporting, the mix/`duck`/`timing` blocks, gain envelope, limiter, EQ, pan, bands/stereo width, extra tracks, loudness versions, and the MCP `voice` enum.

Keys are additive by release unless a row says otherwise; historical meanings are kept where a caller may still meet them.

## Silent tracks, the mix block and loudness (1.13, 2.2.6)

`audio.py` (2.2.6) measures the whole-file peak of every `--music` / `--replace` / `--effects`
file and, under `--duck`, of the voice: at or below `--silence-threshold` (default -50 dBFS)
the track is silent. `--on-silent warn` (default) mixes it and adds `silent: [{flag, path,
peak_db}]` plus a `notes` line; `--on-silent fail` names it in the single `kind: input`
refusal's `problems` with reason `"silent (peak X dBFS)"`. A real run measures every file
that exists. `export.py`'s `loudness` gains `silent: true` for a silent output, whose note
says "output audio is silent" instead of recommending `loudness.py`.

Per-tool keys added in 1.13: `audio` (`audio.py`) reports the mix it built — the
`--voice` level, `stereo_widen`, whether an `--effects` bed was mixed, and with
`--music` the `music_volume` plus a `duck` object naming the threshold (dB and
linear), ratio (the sidechain gate's 9000 since A134), attack, release and `amount_db`
(the depth in dB the bed is lowered under speech) actually used, or `null` when `--duck` was not
given. Since #486 `audio.py` also reports `timing`, `{tempo, atempo, length_samples, sample_rate}`:
the `--tempo` factor and the atempo stages (each 0.5..2.0) it was built from, `--length-samples`,
and the rate that count is in (`null` before a pending input is measured); with
`--length-samples` a `length_samples` verification step decodes the written track and counts its
samples (`expected`, `measured`, `tolerance_samples`: 0 for PCM/FLAC/ALAC, one codec frame for a
lossy codec; `reason: not_measured` and `ok: false` when the count cannot be read).
Since #487 `audio.py --sample-rate HZ` resamples the output and `--channel N` keeps one channel by
index (0-based); the `audio` block reports `channel` and `sample_rate` (`null` when not asked), and
each is read back from the output by probe as a verification step, `sample_rate` and `channels`
(`{expected, measured}`; 1 channel, or 2 with `--stereo`; `reason: not_measured` when probe cannot
read it).
Since #816 the `audio` block also reports `music_start` with music and `effects_start` with effects,
in seconds (default 0). A bed is mixed sample by sample with the main sound, so bed sound mixed after a gap in the main
sound's timestamps plays later on the file timeline by the gap, with or without a start. For a non-zero start and known mix rate, the bed is resampled to that rate
before a sample-unit `adelay` of `round((start - lead) * rate)` samples, where `lead` is a late main
sound's start offset beside a copied picture (0 otherwise), however small; a dry run with no known
rate plans an integer-millisecond delay. The delayed bed's timestamps are then set from its sample count
(`asetpts=N/SR/TB`), because on FFmpeg 7.1 and 8.0 `adelay` padding can have unset timestamps that the bed's trim drops. A zero start leaves the bed where it is without the option and adds
neither filter. A non-zero start must not precede that offset, and must be strictly before the
earliest known of the processed main sound's end, the written output end and the input length the
bed is cut to (`--length-samples` may shorten that bound but does not extend it). An end that is not
known is left out of the bound; with none known (a pending input under `--dry-run`) there is no such
check. Beside a copied picture, a non-zero start is refused when an MPEG-TS/PS `--replace` file has
its own picture and a positive sound offset; extract its sound to WAV or FLAC first.
`loudness.py` reports `measured` (the input's loudnorm measurement,
including `input_lra`) and `targets` (the requested lufs / tp / lra).

## Gain envelope, limiter, bands, EQ and pan (#804–#809)

`audio.py --gain-envelope FILE` / `--gain-point T=DB` (#808) adds `gain_envelope`: `{points, interpolation, target,
first_t, last_t, measured}` and, in a real run of the main track where the envelope alone changes its level
(`measured: true`), a verification step `gain_envelope`: `{tolerance: 0.5, windows: [{start, end, expected_db,
measured_db, ok}], ok}` (`reason: not_measured`, `ok: false` when no window could be read). A dry run, a bed
(`--gain-envelope-target music|effects`) and a run that changes the level some other way too have `measured: false`
and no step. A bed target without a start keeps #808's output-length bound; with a start, `t` is the bed's
own time from where its sound begins and points are bounded by how far the bed is heard (one pass unless
music loops, and never past the output's end). Refused before ffmpeg runs,
kind `input`: `gain_envelope_invalid`, `gain_envelope_order`,
`gain_envelope_range`, `gain_envelope_past_end`, `gain_envelope_conflict`.

`audio.py --limit --limit-mode true-peak` (#806) adds `limiter`: `{mode: "true-peak", ceiling_dbtp,
oversample: 4}` (absent in the default `sample` mode, which is unchanged), and, in a real run, a
verification step `true_peak`: `{expected: the ceiling, measured: the written audio's true peak in dBTP, tolerance: 0.1,
ok}` (`reason: not_measured`, `ok: false` when it could not be read; `reason: silent`, `measured: null`
for digital silence). A dry run shows the plan and measures nothing.

`loudness.py --measure-only --bands GRID` and `--stereo-width` (#805) add `bands` and `stereo_width`
beside the unchanged `measured`: the average level per octave or third-octave band (unweighted dBFS,
over the blocks a gate keeps, edges as used) and the L/R correlation and side-to-mid ratio. A level
or a width that could not be measured is `null` with a note, never a number; `decode_passes` says
how many decodes the block took (1; the `measured` pass is another). Details in `references/scripts.md`.

`audio.py --eq BAND` / `--eq-file FILE` / `--eq-max-gain DB` (#804) is a typed parametric EQ on the main track
(after `--voice`, before `--gain` and the dynamics; refused beside `--track`). A band is `TYPE:FREQ[:GAIN][:q=Q][:order=1|2]`,
TYPE `peak`, `lowshelf`, `highshelf`, `highpass` or `lowpass`, or an object `{type, freq_hz, gain_db, q, order}` in a
`{"bands": [...]}` file; a curve file is `{"grid": "octave" | "third_octave", "gains_db": {centre: dB}}`. Ranges: frequency
20 Hz..min(20 kHz, 0.45 x the rate the bands run at, the track's or `--sample-rate` when that is lower), gain -24..+24 dB,
Q 0.1..20, at most 31 bands; each is refused before ffmpeg runs, a dry run included, as `eq_out_of_range` (never clamped),
an unreadable band as `eq_band_invalid`, a gain beyond `--eq-max-gain` (either sign; a curve is held to it as asked and as
applied) as `eq_over_max_gain`, a centre the grid lacks as `eq_grid_centre`, a bad file as `eq_file_invalid`, and
`--eq` with `--eq-file` (or `--eq-max-gain` with neither) as `eq_flags`. The result adds `eq`: the bands applied, in order,
`{type, freq_hz, gain_db, q[, order][, target_db]}` (`gain_db` null for a pass band; a dry run lists the plan), and for a curve
`eq_curve: {grid, q, max_fit_error_db}`. A band that can raise the level adds, in a real run, the verification step `eq_peak`:
`{expected: "below -0.01 dBFS", measured: the written audio's sample peak, ok}`, `ok: false` with `reason: clipped` when the
peak is at full scale, `not_measured` when it could not be read, `silent` for digital silence.

`audio.py --pan`, `--music-pan` and `--effects-pan` (#809) add `pan`: one entry per panned source keyed by
its flag, `{position, law, mode, gains_db: {left, right}}` (absent without a pan). `mode` is `place` for a mono
source written as stereo and `balance` for a stereo source (each side kept in its channel, the far side
lowered by the law); `gains_db` is null for a side the pan silences. The refusal reasons are `pan_range`,
`pan_conflict` and `pan_channels`, all `kind: input`.

## Added in 2.20 (all additive)

| key | tool | what it holds |
|---|---|---|
| `verification[]` step `duration` (`property: audio_duration`) | `loudness.py` | the output's sound against the input's, to one AAC frame (at least 0.03 s): a levels pass changes no timing. A length that cannot be read fails the step with `reason: not_measured` |
| `tracks` | `audio.py --track` (#420) | one entry per audio stream of the written file, in order, the input's own sound first: `{index, file, title, language, channels, duration}`. `file` is the source; the other four are read back from the output (ffprobe's tags and channels, the decoder's count for `duration`, seconds), `null` where the file holds none or the length could not be counted; a dry run lists the names and languages asked, with `channels` and `duration` null. A `track_tags` step compares the names and languages asked with the file (`.mov` stores a language only from QuickTime's table, so one it does not keep fails the step), the `streams` step counts the audio streams, and a `track_duration` step with `reason: not_measured` says a length could not be counted. A track longer than the picture by more than a frame is kept whole and warned (`track_longer_than_picture`) |

## Added after 3.1.8 (additive; delivery masters and versions, #417–#423)

| key | tool | what it holds |
|---|---|---|
| `versions`, `outputs` | `loudness.py --versions` | one row per target `{target, output, targets, result}` (top-level `output` is null) and the files written; each version's `loudness` and `duration` steps carry `version`, and `verified` holds only when every version met its own target. An empty list is refused; a `--plan` path that is one of the version files is refused (`output_path_taken`) |

## MCP `audio` tool

The MCP `audio` tool publishes `voice` as `{"type": "string", "enum": ["light",
"medium", "strong"]}`. A client that still sends the 1.12 boolean `{"voice":
true}` keeps working: `true` emits the bare `--voice`, which is `medium` — the
chain the flag has always produced. Send the string when you can; the boolean
is accepted at runtime and means `medium`.
