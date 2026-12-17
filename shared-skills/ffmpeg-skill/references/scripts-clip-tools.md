# Script reference — Clip tools

waveform.py/audiogram, freeze.py, pad.py, speedramp.py, loop.py, broll.py, metadata.py (chapters/tags/auto-chapters) and grid.py. Open for those tools. `--help` on the script lists every flag.

### waveform.py — audio visualization and cut-review PNGs
```
waveform.py INPUT [--style waveform|spectrum] [--width W] [--height H] [--fps N]
                   [--color C] [--background C] [--waveform-mode M] [--split-channels]
                   [--image PATH] [--image-fit cover|contain|blur]
                   [--position bottom|centre|top|strip] [--vis-height FRAC] [--opacity 0..1]
                   [--platform NAME] [--srt FILE | --text FILE] [--title TEXT] [--brand brand.json]
                   [--on-silent warn|fail] [--silence-threshold -50] [-o OUT]
waveform.py INPUT --at TIME [--at TIME ...] [--window SECONDS] [-o OUT.png]
```
Renders the input's audio as a video: `--style waveform` (default, FFmpeg's
`showwaves`) draws amplitude over time; `--style spectrum` (`showspectrum`)
draws a frequency-over-time heatmap instead, reading more out of dense
mixes at the cost of being less immediately readable. The output always
carries the audio it visualizes. The default output of an audio input is
`<name>_waveform.mp4` (an audio extension cannot hold the picture), and `-o` with an audio
extension is refused. For an audio-only input (no video stream
needed) or any file with an audio track worth visualizing.

For cut review, `--at` draws one waveform PNG per supplied time. The orange line marks
that time and the label states the selected window length. `--window` is the full span
around each point (default 2 seconds, maximum 30). Near either end it is clipped to the
source. For multiple points, the file names use `_01.png`, `_02.png`, and so on.
Use `--audio-stream` to choose the track. The JSON lists the written paths and windows in
`waveforms`, or planned paths and windows in `planned_waveforms` on a dry run.
Listen to the cut when deciding whether it interrupted speech.

**Audiogram (1.16).** `--image PATH` puts a local still behind the
visualisation, which is what turns a podcast episode into something postable.
`--image-fit cover` (default) scales to cover and centre-crops; `contain` pads
with `--background`; `blur` uses fit.py's blurred-pad plate. `--position`
places the band (`strip`, the default, is a band of `--vis-height` -- a
fraction of the frame, default 0.35 -- along the bottom, the podcast
convention); `--opacity` fades the visualisation over the plate. `--platform`
takes the frame size and fps from the delivery table and refuses a destination
with no frame (`podcast`) -- the still is fed at that rate, so the plate cannot
quietly decide the output's frame rate, and the run verifies the rate it
announced along with the frame size and the duration. `--image` must be a file
ffmpeg can actually decode: one that is not is refused (`kind: input`) before
any encode starts. `--title` draws one label through graphics.py's
sticker template and `--srt`/`--text` burns captions by running caption.py
afterwards -- both as second processes, so neither of those code paths is
re-implemented here. `--image` must be a readable local file: a URL is refused
(`kind: input`), nothing is fetched, and the skill never invents cover art --
give an image or a colour. The title and caption stages receive `--overwrite`, `--timeout`,
`--fast` and `--dry-run`, and a failed stage reports that tool's own error kind; a missing
`--srt`/`--text` file is refused (`kind: input`) before anything is encoded. Without any of
these flags the command line is byte-identical to 1.15's. Every run's result carries an `audiogram` object (style,
background, image, position, vis_height, platform, captions, title, stages,
verified). A real run peak-measures the input audio: at or below `--silence-threshold`
(default -50 dBFS) the render is a flat line, so `--on-silent warn` (default) renders it with
`silent: true` and a note and `fail` refuses (`kind: input`) before encoding; `silent` is
`null` under `--dry-run`. An `--image` ffprobe reports as 0x0 is refused as undecodable.
`render.py --template audiogram` is the one-call form; it is
deliberately not part of `--template all`.

### freeze.py — hold a frame for N seconds
```
freeze.py INPUT --hold T [--at T] [--mode insert|extend] [-o OUT]
```
`--at` (default: the last frame) is the timestamp to freeze; `--hold` is
how long the freeze lasts. `--mode insert` (default) inserts the hold at
`--at`, pushing everything after it later by `--hold` seconds. `--mode
extend` only works with `--at` at (or past) the clip's end and just makes
the last frame last `--hold` seconds longer, with nothing pushed; `--mode insert` at
the clip's end (no `--at`) does the same. Audio is
silent during the held frame in `--mode insert` (there is no source audio
for a frozen moment that didn't exist before). A hold inside the clip or at
its start drops a subtitle/data track rather than copy it with timestamps that
no longer match the pushed picture (`dropped_non_av_streams: true` in the
result), as `fit.py --method speed` does; a hold of the last frame (`--mode
extend`, or no `--at`) pushes nothing and keeps it.

### pad.py — add black/silent padding at the start/end
```
pad.py INPUT [--start T] [--end T] [--color C] [-o OUT]
```
Distinct from `fit.py --fit pad`, which pads the *frame* (letterbox/
pillarbox bars around each existing frame) -- this pads the *timeline*:
extra seconds of solid colour and silence before and/or after the clip's
existing content (seconds or `mm:ss`). At least one of `--start`/`--end` must be > 0.

### speedramp.py — step through different speeds across a clip
```
speedramp.py INPUT --segment START-END:FACTOR [--segment ...] [-o OUT]
speedramp.py INPUT --speed FACTOR [--start TIME] [--end TIME] [-o OUT]
```
Distinct from `fit.py --duration --method speed`, which applies one
constant factor to the whole clip -- this takes a list of `--segment`
pieces (repeatable) covering the clip start to end with no gaps or
overlaps, each played at its own constant speed (pitch-preserving audio,
matching `fit.py`), then concatenates them: "speed up, then slow way down
for the punch, then speed back up," built from a few constant segments
rather than a continuous curve. `START`/`END` take seconds or `mm:ss`;
`FACTOR` is 0.05..20 (2.0 = twice as fast,
0.5 = half speed). Picking exactly where a ramp should ease in or out is a
judgement call for the calling agent, made concrete here as the segment
boundaries it supplies.
`--speed F --start A --end B` (since #676) is one span at F and the rest at 1x, the same command as
`--segment 0-A:1 --segment A-B:F --segment B-END:1`; `--start` defaults to 0 and `--end` to the clip's
end. It is either that or `--segment`, never both, and `--start`/`--end` without `--speed` are refused.
A subtitle/data track in the source is not carried into the retimed/concatenated
output; the result says so with `dropped_non_av_streams: true`.

### loop.py — repeat a clip
```
loop.py INPUT --times N | --duration T [--crossfade S | --boomerang] [-o OUT]
```
`--times` repeats the whole clip that many times back to back (2 =
original + 1 repeat). `--duration` instead loops (and trims the last
repeat) to hit an exact target length. For a background loop, an ambient
bed, or filling a fixed slot length with a short clip. Without `--crossfade`
the loop point is not smoothed: a clip that doesn't already loop cleanly
shows a visible cut/pop at each repeat.
`--crossfade S` makes the clip loop first: its last S seconds (whole frames)
fade into its first S, picture and sound, so each seam continues the motion.
One repeat is then the clip minus S (a 4 s clip with `--crossfade 1` repeats
every 3 s), S may be at most half the clip, and `--times 1` writes one
seamless loop file. The repeat is written losslessly to a temporary file
first, so the output still has a single lossy encode.
Every run except `--boomerang` measures the first seam of the written file
(`seam`: the picture step across it against the typical step between
neighbouring frames, and the sound level step in dB) and checks the length
against the request (`expected_duration`, within 1.5 frames).
`--boomerang` plays the clip forward, then backward (frames 0..N-1, then
N-2..1, repeated), so any clip loops without a jump and neither turnaround
frame is shown twice. `--times` then counts round trips (1 is allowed), and
`--duration` trims the last one. A boomerang is silent (reversed sound plays
backwards; a source's audio is dropped with a `notes` line), so add a bed with
`audio.py`. It holds the decoded clip in memory like `reverse.py` and warns
above ~2 GiB; a clip needs 3 frames at least, and one cycle at most 32767
(ffmpeg's `loop` filter).

### broll.py — cut away to a B-roll clip and come back
```
broll.py A.mp4 --insert B.mp4 --at T [--duration D | --end T2] [--from T3]
               [--insert ... --at ...] [--audio a|b|mix] [--pad-color black] [-o OUT]
```
A plays as it is; during each window B's picture is shown instead (scaled and
padded to A's displayed frame, A's fps; a 90° or 270° rotation swaps the
stored size), and A resumes at its own time when the window
ends -- a cutaway, not a splice, so the output is exactly as long as A. One
`--insert`/`--at` pair per cutaway (`--duration`, `--end`, `--from` are per
cutaway too, or given once for all; defaults 4 s and 0); windows may not
overlap or run past A's end, and B must have enough material from `--from`.
A still picture as B is shown for the whole window.
`--audio a` (default) keeps A's audio untouched and stream-copied; `b` replaces
it inside each window with B's; `mix` plays both. The output's length is
verified against A's.
A subtitle/data track in the source is not carried into the retimed/concatenated
output; the result says so with `dropped_non_av_streams: true`.

### metadata.py — chapter markers and container tags, streams copied
```
metadata.py INPUT [--chapters chapters.txt | --clear-chapters | --auto-chapters]
                  [--min-chapter S] [--max-chapters N] [--from silence|scenes|both]
                  [--silence-threshold dB] [--silence-min S] [--scene-threshold N]
                  [--chapters-out FILE] [--description-out FILE]
                  [--title T] [--artist A] [--album A] [--comment C] [--date D] [--genre G] [-o OUT]
```
`chapters.txt` holds one chapter per line, `TIME TITLE` (cut.py's time syntax:
seconds, mm:ss, hh:mm:ss.ms; a `-`, dash, `|` or `:` between the two, as in
`0:00 - Intro`, is not part of the title); each chapter ends where the next starts and the
last runs to the end of the file. Starts must ascend and lie inside the file.
Every stream is `-c copy` (bit for bit; `probe` reports the result under
`chapters` and `tags`), so this is instant and lossless. Chapter markers need a
container that can hold them (.mp4/.m4v/.m4a/.mov, .mkv/.mka/.webm); `.wav`,
`.gif`, `.mp3` and `.flac` outputs are refused for `--chapters` rather than
silently dropping them. Tags alone are written to any container that has them.
`--clear-chapters` removes existing markers; an empty tag value (`--comment ""`)
clears that tag. Because nothing is converted, an output container that does not take one of
the source's streams as it is refuses the run before ffmpeg starts (`kind: input`, a dry run
too): a SubRip or ASS track into `.mp4`/`.mov`, a mov_text track into `.mkv`, a data stream
(a timecode track) into Matroska or WebM, an attachment outside Matroska. Keep the source's
container (the default output does), or change it first with `export.py --preset copy`, which
converts a text track. An audio-only extension for a source with a picture is refused too
(reason `output_extension_audio_only`).

**Proposed chapters (1.16).** `--auto-chapters` measures the file's own
structure instead of reading a file: silencedetect for the pauses (`--from
silence`), scdet for the scene cuts (`--from scenes`), both by default. A
chapter starts where speech resumes; a scene cut within 1 s of one is the same
event and merges to `silence+scene` evidence, which `--max-chapters` never
drops before a single-evidence marker. `--min-chapter` (default 60, a
long-form default) is the shortest chapter, and nothing is proposed within it
of the end of the file. **Two detectors mean two full decodes of the input**
(`notes` says so); `--from silence` is the cheap path. Every title is
`Chapter N` and the result says `"titles": "placeholder"`: the skill proposes
where a chapter starts, it cannot know what is in one -- naming them is the
caller's job, and asking this skill to do it is a refusal.
`--chapters-out FILE` writes the proposal in this tool's own `--chapters`
format, so the titles can be edited and fed straight back;
`--description-out FILE` writes the YouTube block (`00:00 Chapter 1` per
line, rounded down to the second). The output is still `-c copy`. An input
with no video degrades to `--from silence` with a note; an explicit `--from
scenes` on it is refused, as is `--from silence` on an input with no audio.
The result gains `auto_chapters` (source, min_chapter, proposed, kept,
titles, chapters with their evidence, description_block, files).

### grid.py — composite clips into a grid
```
grid.py CLIP1 CLIP2 [...] --cols N --rows N [--cell-width W] [--cell-height H]
                          [--label auto|none] [--font NAME] [--audio-from I]
                          [--pad] [-o OUT]
```
Letterboxes every clip into a common `--cell-width`x`--cell-height` cell (no
stretching) and tiles them `--cols`x`--rows`, filled left-to-right,
top-to-bottom -- the input count must equal cols*rows exactly. `--label auto`
(default) burns each clip's filename (extension stripped) into its cell's
bottom-right corner; `--label none` skips it. No audio unless `--audio-from`
picks one input's track by index -- mixing every clip's audio together is
rarely useful for a comparison grid, so this tool never does that silently.
Runs only as long as the shortest clip by default; `--pad` instead holds
each shorter clip's last frame (with silence) out to the longest. A still
picture fills its cell for the grid's length; a grid of stills only is refused.

