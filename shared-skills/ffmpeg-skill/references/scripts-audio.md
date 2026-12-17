# Script reference — Audio

audio.py in full: voice/denoise chains, music/effects beds and ducking, pan, downmix, limiter/true-peak, gain envelope, EQ, tempo/length-samples, channels/sample rate, multi-track output. Open before audio mixing or clean-up. `--help` on the script lists every flag.

### audio.py — clean-up, music, ducking, layout
```
audio.py INPUT [--voice [light|medium|strong]] [--denoise [--denoise-strength 25]] [--gain dB]
         [--music FILE [--music-start S] [--music-volume -14] [--duck [--duck-amount 12] [--duck-threshold -26.02]
          [--duck-attack 20] [--duck-release 400]] [--music-loop]]
         [--effects FILE [--effects-start S] [--effects-volume -14]] [--stereo-widen 0..1]
         [--pan P] [--music-pan P] [--effects-pan P] [--pan-law -3|-4.5|-6|0]
         [--fade-in S] [--fade-out S] [--stereo | --mono | --downmix] [--replace FILE]
         [--tempo FACTOR] [--length-samples N] [--channel N] [--sample-rate HZ] [-o OUT]
audio.py INPUT (--gain-envelope FILE.json | --gain-point T=DB ... [--gain-interpolation linear_db|linear_amplitude|step])
         [--gain-envelope-target main|music|effects] [-o OUT]
audio.py INPUT --track FILE [--track FILE ...] [--track-name NAME ...] [--track-lang CODE ...] [--audio-stream N] -o OUT.mov|.mkv|.mp4
```
`--denoise` is `afftdn=nf=-N:tn=1`, where N is `--denoise-strength`, the noise
floor in dB below full scale (20..60, default 25). It is the starting floor that
`tn=1` then tracks, not an amount removed; ffmpeg's `nf` accepts -80..-20 only, so
values under 20 are refused before ffmpeg runs.

`--voice` takes a strength; a bare `--voice` is `medium`, the chain it has always
produced. The exact filter chains:

| level | chain |
| --- | --- |
| `light` | `highpass=f=80,acompressor=threshold=-18dB:ratio=2:attack=5:release=80:makeup=1` |
| `medium` | `highpass=f=80,deesser=i=0.4,afftdn=nf=-25:tn=1,acompressor=threshold=-18dB:ratio=3:attack=5:release=80:makeup=2` |
| `strong` | the `medium` chain, then `deesser=i=0.6,acompressor=threshold=-24dB:ratio=4:attack=5:release=120:makeup=3,alimiter=limit=0.891251:level=disabled:latency=1` |

`light` for a good room (rumble and level only, noise floor and sibilance left
alone), `medium` for a normal talking head, `strong` for phone/laptop audio.
`strong` is the only level with a limiter, so it is the only one whose peaks
stop at −1 dBFS: `medium` (the default, and the chain a bare `--voice` gets) can
clip a hot source, since its make-up gain has nothing above it — normalise
afterwards with `loudness.py`, or use `strong`, which measures quieter and safer.
`--voice` with `--denoise` runs the level's chain with `afftdn=nf=-N:tn=1` at
`--denoise-strength`: `light`, which has no denoise of its own, gets it after the
highpass, and `medium`/`strong` run their own denoise stage at that strength
(25 by default, the chain they have without `--denoise`). A parameter of a switch
that is off is refused, as the `--duck-*` flags are: `--denoise-strength` without
`--denoise`, `--music-volume`, `--music-fade-out` or `--music-loop` without `--music`,
`--effects-volume`, `--music-start` or `--effects-start` without its bed (a value equal to the
default is not seen as given).
`--duck` lowers the music by `--duck-amount` dB (0..60, default 12) while the speech is above
`--duck-threshold`, and leaves it at its level in the pauses: a sidechain gate keyed by the
speech passes the bed under speech, and that part, scaled by `-(1 - 10^(-amount/20))`, is added
back to the bed (`sidechaingate=threshold=0.05:ratio=9000:range=0:knee=1:attack=20:release=400`, then
`volume=-0.748811` for 12 dB, by default). Through 3.8.8 it was a sidechain compressor whose
ratio was `amount/3` (at least 2), so the depth followed the speech's level, not the flag
(audit A134). `--duck-threshold DB` (default −26.02 dBFS, i.e. the 0.05 linear),
`--duck-attack MS` (20) and `--duck-release MS` (400) move each one; a lower
threshold ducks on quieter speech, a shorter release brings the bed back faster.
`--json`'s `audio` block reports the settings the run actually used.
`--music-start SECONDS` and `--effects-start SECONDS` (finite, 0..100000; default 0) place a bed on
the output timeline. A bed is mixed sample by sample with the main sound, so bed sound mixed after a gap in the main
sound's timestamps plays later on the file timeline by the gap, with or without a start. For a non-zero start and known mix rate, the bed is resampled to that rate before
a sample-unit `adelay` of `round((start - lead) * rate)` samples, where `lead` is a late main sound's
start offset beside a copied picture (0 otherwise), however small. A zero start leaves the bed where it is without the option and adds neither filter;
a dry run with an unknown rate plans an integer-millisecond `adelay`. The delayed bed's timestamps are then set from its sample count
(`asetpts=N/SR/TB`), because on FFmpeg 7.1 and 8.0 `adelay` padding can have unset timestamps that the bed's trim drops. The delayed music is what loops, fades and is ducked;
effects remain outside ducking. A non-zero start before a copied picture's late main sound is
refused with the sound's start time. A start whose rounded sample is at or after the earliest
known of the processed main sound's end, the output end and the input length the bed is cut to is
also refused: `--length-samples` can shorten that bound but does not extend it. An end that is not
known is left out; with none known (a pending input under `--dry-run`) there is no such check. Beside
a copied picture, a non-zero start is refused when an MPEG-TS/PS `--replace` has its own picture and
a positive sound offset; extract its sound to WAV or FLAC first. A non-zero start option without its bed, and either start beside `--track`, is refused.
`--effects FILE` mixes a third track (sound effects, atmos) at
`--effects-volume` and is never ducked — effects are cut to the picture.
Every `--music` / `--effects` / `--replace` file is checked before ffmpeg runs (under
`--dry-run` too): missing, empty, unreadable or with no audio stream, all of them are named in
one refusal (`kind: input`, `problems: [{flag, path, reason}]`).
Each of those files, and under `--duck` the voice, is also measured (whole-file peak, not
under `--dry-run`): at or below `--silence-threshold` (default -50 dBFS) it is silent.
`--on-silent warn` (default) mixes it anyway and reports `silent: [{flag, path, peak_db}]`
plus a note; `--on-silent fail` adds it to the same refusal with reason `silent (peak X dBFS)`.
`--pan P` (#809; -1 full left, 0 centre, +1 full right) writes stereo with a stated law, `--pan-law` (-3 default,
-4.5, -6, 0: the dB each side loses at the centre). A mono source is placed: left/right gains are
cos/sin((P+1)pi/4) at -3 (constant power, what `--stereo` does at P=0: -3.01 dB a side), (1-P)/2 and (1+P)/2 at -6,
their geometric mean at -4.5, min(1, 1-P) and min(1, 1+P) at 0. A stereo source is balanced, not summed: each side
stays in its own channel (no left-to-right bleed), the near side is untouched and the far side falls by the law's gain
over its gain at the centre, so P=0 is a null. `--music-pan` and `--effects-pan` do the same to a bed before it is
ducked and mixed, with the same `--pan-law`. The order is `--channel` or `--downmix` first (one kept channel is
placed, a fold-down balanced), `--stereo-widen` next, the pan last, so the position asked is the position written. The
filter is `pan=stereo|c0=GL*c0|c1=GR*c0` (`c1` for a stereo source). The result's `pan` has one entry per panned
source, keyed by its flag: `{position, law, mode: place|balance, gains_db: {left, right}}` (null where the pan
silences a side). Refused (`kind: input`): a position outside -1..1 or a law that is not listed (`pan_range`),
`--pan-law` with nothing to pan, a bed pan with no bed, `--pan` beside `--mono` or `--stereo`
(`pan_conflict`), a track of more than two channels without `--downmix` (`pan_channels`), and any pan beside
`--track` (`track_rebuilds_sound`). The length is unchanged.
`--stereo-widen 0..1` widens the stereo image (`extrastereo=m=1+2*amount`) and
needs a real stereo source: it scales the side signal (L−R), so a mono track
duplicated to two channels has nothing to scale. A 1-channel input is refused
(`kind: input`) — `--stereo` duplicates it but does not widen it — and more than
two channels are refused unless `--downmix` is given too, in which case the
widening runs on the stereo fold-down. `--downmix` folds 5.1/7.1 to stereo with
the ITU-R BS.775 weights (centre and surrounds at -3 dB, LFE dropped), scaled so
each side's gains sum to 1: in-phase channels cannot clip, and a front channel
alone comes out 7.7 dB lower than it went in (9.9 dB on 7.1; follow with `loudness.py`).
`--mono` averages a stereo pair,
leaves a 1-channel input untouched and downmixes >2 channels through
swresample. Video is always stream-copied, and so is a subtitle/data track
when the container can hold it (`dropped_non_av_streams` says when it could not).
`--limit` (and `--voice strong`'s limiter) is `alimiter` with `level=disabled:latency=1`: the
look-ahead is compensated, so the limited sound starts on the input's own sample instead of
`--limit-attack` (5 ms, 240 samples at 48 kHz) late against the picture (#476). With `--music`
or `--effects` both limiters run on the mix, after the beds are added: the combined mix is
limited before it is encoded (A129). A lossy output (`.m4a`, `.mp3`, `.opus`, AAC beside a
picture) can then peak over the ceiling, since the encoder works after the limiter; use
`loudness.py` for final levels, which measures the written file. Without a bed they run on the
main track, where they always ran.
`--limit-mode true-peak` (#806; `sample`, the default, is the limiter above, byte for byte) holds
`--limit-ceiling` in dBTP: the limiter runs between `aresample` to 4x the sample rate and back
(`aresample=192000:filter_size=128:cutoff=0.995,alimiter=...,aresample=48000:...` on 48 kHz sound; the
longer filter keeps the 20 kHz third octave, which swresample's default took 0.6 dB off, #842), so a peak between
two samples is limited as the sample it becomes in a decoder's resampler. The way back from 4x adds a little
where the limiter worked hard (25 dB of drive over a -1.1 dBTP ceiling came back at -0.6): when the `true_peak`
step is over, the run is repeated with the 4x limit lowered by the excess, up to three runs in all, and a
file still over the ceiling then fails with `kind: verification` (the output is kept). `alimiter`'s `latency=1` is
in time, so the sound is not delayed and the length is kept. The result gains `limiter:
{mode, ceiling_dbtp, oversample}` (this mode only) and a verification step `true_peak`
(`{expected: the ceiling, measured: ebur128's true peak of the written audio, tolerance: 0.1,
ok}`; `reason: not_measured` when it could not be read, `silent` for digital silence); a real run
only, `--dry-run` shows the graph and measures nothing. Sound already under the ceiling comes back
within the resampler's error (a null test of 2 s of four tones, 440 Hz to 15 kHz, measured -92 dBFS
RMS), not bit for bit. A lossy output can still peak over the ceiling after the encoder; the
step measures the written file, so it says so. An input whose rate a dry run cannot read is planned at 48 kHz.
`--gain-envelope FILE` / `--gain-point T=DB` (#808) ride the level over time: a list of (time, dB) points on the
input's clock, `{"interpolation": "linear_db", "points": [{"t": 12.0, "gain_db": 0}, {"t": 12.2, "gain_db": -6}]}` or one
`--gain-point 12.2=-6` per point (repeatable; `--gain-interpolation` for these). Before the first point and after the last
the end values hold. `linear_db` (default) is a straight line in dB between points, `linear_amplitude` a straight line in
amplitude, `step` a jump at each point (equal times are a jump, `step` only). Gain is -96..24 dB per point, `t` is 0 or
more and strictly increasing, at most 10000 points. It is applied per sample, `aeval=exprs='val(ch)*...'` with the gain an
expression of the sample's own time (a balanced `if(lt(t,T),..,..)` tree, so a sample costs log2(points); a graph past
one argument goes to ffmpeg in a file as every long graph does), not `volume=eval=frame`, which steps once per frame
(1024 samples). `--gain` is added to it (it runs first), `--fade-in`/`--fade-out` come after it, `--duck` is independent
(an envelope on `--gain-envelope-target music` is applied to the bed before it is ducked and mixed; `effects` likewise;
`main` is the default). A bed target without a start keeps #808's output-length bound; with a start, `t` is the bed's own time from where its
sound begins and points are bounded by how far the bed is heard (one pass unless music loops, and never past the output's end). Refused before ffmpeg runs, kind `input`: `gain_envelope_invalid`
(an unreadable or malformed file, no points or over 10000, a `--gain-point` that is not `T=DB`, an unknown interpolation),
`gain_envelope_order`, `gain_envelope_range`, `gain_envelope_past_end` (a point later than the target media, 10 ms of slack),
`gain_envelope_conflict` (`--gain-envelope` with `--gain-point` or `--gain-interpolation`, `--tempo`, or a target bed that was not given) and, beside
`--track`, `track_rebuilds_sound`. The result's `gain_envelope` is `{points, interpolation, target, first_t, last_t, measured}`;
where the envelope is all that changes the main track's level (no `--voice`, `--denoise`, dynamics, bed, fade, channel
change or `--replace`) a real run adds a `gain_envelope` step that measures the source's and the written file's RMS in up to
six windows, one in the middle of each stretch of the envelope of at least 4 ms, and holds the difference to the envelope's
gain there within 0.5 dB (`reason: not_measured` when no window could be read); otherwise `measured` is false and nothing
is claimed. The sound's length in samples and a copied picture are as in any other `audio.py` run.

`--eq BAND` (repeatable), `--eq-file FILE` and `--eq-max-gain DB` (#804) are a typed parametric EQ: `TYPE:FREQ[:GAIN][:q=Q][:order=1|2]`
with TYPE `peak` (ffmpeg's `equalizer`, Q 1), `lowshelf` / `highshelf` (Q 0.7071) or `highpass` / `lowpass` (-3 dB at FREQ, 2 poles,
`order=1` for one; no gain), e.g. `--eq peak:1000:+3:q=1.0 --eq lowshelf:120:-2 --eq highpass:40`. All are IIR biquads, so the
sound is not delayed and the length is kept (a click at sample 4800 comes out at 4800; a 12 kHz low-pass moves it one sample).
The bands run in the order given, on the main track (not the beds), after `--voice` and before `--gain`, the gate, the
compressor and the limiter, in double precision; `--voice` keeps its own highpass and `--eq` adds to it. Frequency
20 Hz..min(20 kHz, 0.45 x the rate the bands run at: the track's, or `--sample-rate` when lower), gain -24..+24 dB, Q 0.1..20, at
most 31 bands: anything outside is refused before ffmpeg runs (`eq_out_of_range`), as are a band over `--eq-max-gain` (`eq_over_max_gain`,
either sign), an unknown type or option (`eq_band_invalid`), `--eq` with `--eq-file` (`eq_flags`) and `--eq` beside `--track`.
`--eq-file` is JSON: `{"bands": [{"type": "peak", "freq_hz": 1000, "gain_db": 3, "q": 1.0}, ...]}` (the same bands, the same
checks), or a curve `{"grid": "third_octave", "gains_db": {"63": 1.5, "125": 1.0, ...}}` on the `octave` (31.5 Hz..16 kHz) or
`third_octave` (ISO 266, 25 Hz..20 kHz) grid, a centre left out being 0 dB and one the grid lacks `eq_grid_centre`. A curve is
one peaking band per centre (Q 0.8 octave, 2 third-octave) whose gains are solved so that the response averaged over each
band is the gain asked: neighbouring bands overlap, so the gains applied differ from the asked ones (`target_db` beside `gain_db`
in `eq`, `eq_curve.max_fit_error_db` the modelled error left), and a curve that is not smooth needs larger ones (a lone +6 dB
centre takes +16 dB there and -8.7 dB beside it). On pink noise the third-octave and octave bands of the output measured within
0.15 and 0.09 dB of the input's plus the gain asked (`loudness.py --measure-only --bands`). A gain of 0 applies no band: the sound is
bit for bit the input's. `--eq-max-gain` holds a curve's asked and applied gains both. A boost raises the level, and a peak at
full scale in a 16-bit file is a clip: the `eq_peak` step measures the written file and fails with `reason: clipped`; follow a boost
with `loudness.py` for final levels. Result: `eq` (the bands applied), `eq_curve` (a curve only).
The typed dynamics flags speak dB where the filter takes a linear value: a knee
(`--comp-knee`, `--gate-knee`) is 0..18.06 dB, the filters' linear 1..8, default 9.03 dB
(2.82843); the defaults `--help` gives are ffmpeg's own, in the flag's unit (A135).
`--bitrate` is the AAC rate beside a picture (192k) and the rate of a lossy audio output's
codec (`.m4a`/`.aac` 256k, `.mp3` `-q:a 0`, `.ogg` `-q:a 6`, `.opus` 128k when it is not given);
`.wav`, `.aif`/`.aiff` and `.caf` (PCM), and `.flac` and `.mka` (FLAC), refuse it (A143). A `--music-fade-out` on a bed shorter than the output (and
not `--music-loop`ed) ends where the bed ends (A142).
With `--replace`, `--music` or a kept picture the sound is padded with silence or trimmed to the
source's length counted in samples at the track's rate (`apad=whole_len=N,atrim=end_sample=N`),
so it is exact to the sample, not to the millisecond (#478). Sound that starts after the picture
keeps its start and still ends with the picture (a trim on the timestamp follows the count).
A fade-out ends where the output ends, which is `--length-samples` when that is given.
`--tempo FACTOR` (0.1..10) changes the main track's tempo and keeps its pitch: `atempo` stages of
0.5..2.0 whose product is the factor (3 is `atempo=2,atempo=1.5`, 0.3 is `atempo=0.5,atempo=0.6`).
atempo's own output length is close to, not exactly, the input's divided by the factor, so
`--length-samples N` pads with silence or trims the output to exactly N samples per channel at the
track's rate; the result's `length_samples` verification step decodes the written track and counts
them (exact for PCM/FLAC/ALAC, within one codec frame for a lossy codec). Both need an audio output,
or for `--tempo` a `--replace` track beside the picture: the input's own sound beside its
stream-copied picture would drift from it (`fit.py --method speed` retimes both). `timing` reports
`{tempo, atempo, length_samples, sample_rate}`.
`--channel N` keeps channel N of the track (0-based, `pan=mono|c0=cN`, first in the chain) as a
1-channel output, or both sides of a stereo one with `--stereo`; an index past the track's channels
and `--downmix` are refused. `--sample-rate HZ` (1000..768000) resamples the output (`aresample`,
after the mix and the fades; `--length-samples` counts in this rate). Each is read back from the
output by probe as a verification step, `channels` and `sample_rate` (`expected`, `measured`), and
the `audio` block reports `channel` and `sample_rate`.
For a stereo recording with only the right microphone usable, run
`audio.py in.wav --channel 1 --stereo -o recovered.wav`. FFmpeg's equal-power mono-to-stereo
upmix sends the same signal to L and R at 1/√2 of the selected channel's amplitude (about
−3.01 dB per side). Run `loudness.py` after this for final levels.

`--track FILE` (repeatable, #420) writes several audio streams into one file, one per source: the
input's own sound (`--audio-stream N`) first, then the first audio stream of each FILE, after the
input's picture (stream-copied; an audio input writes no picture). Each track is written as it is
(no filter runs): its own channel layout, sample rate and length (nothing is padded or trimmed), as
PCM 24-bit in `.mov` and `.mkv` and AAC (`--bitrate`, default 192k) in `.mp4`. `--track-name NAME`
(alias `--track-title`, as caption.py's) and `--track-lang CODE` (alias `--track-language`) are repeated in the same
order, the input's own sound first; an empty value leaves that track as its source has it. Either
label may also be given with no `--track` at all (#807): it then names the input's own sound alone,
written by the same path, and the refusals beside the labels alone name the label flags, not `--track`.
A language is an ISO 639-2 code of three lowercase letters. `.mov` keeps only the languages QuickTime
has a code for (`eng`, `jpn`, `fra`, `ger`, `chi` ...; `deu` and `zho` read back as none), `.mp4` and `.mkv` keep
any; a name is the title tag in `.mkv` and the handler name in `.mov` and `.mp4`. The result's `tracks`
lists each stream of the written file: `index`, `file` (its source), `title`, `language`,
`channels` and `duration` (the decoder's count, seconds), read back from the output; a
`track_tags` step compares the names and languages asked with the file (`verified` is false when
one was not kept) and the `streams` step counts the audio streams. A track longer than the picture
is kept whole and warned (`track_longer_than_picture`). Refused, with `error.reason`: an output that is
not `.mov`, `.mkv` or `.mp4` (`track_container`; a WAV holds one stream, and FFmpeg's MXF muxer
stores no names or languages and cuts every track to the shortest), a flag that changes the sound
(`track_rebuilds_sound`: run audio.py on each stem first, then add the results), more titles or
languages than tracks (`track_labels`), and a language that is not three letters (`track_language`).
A BWF or multitrack WAV with a start timecode is not written.

