# Script reference — Fit and picture tools

fit.py (duration/aspect/box/rotate/flip, crop-path, zoom), crop.py, cropdetect.py, deinterlace.py, denoise.py, redact.py, sphere.py, straighten.py, insert.py, background.py, reverse.py, stabilize.py and sequence.py. Open before reframing or a picture fix. `--help` on the script lists every flag.

### fit.py — target duration and/or aspect, an exact box, rotate/flip
```
fit.py INPUT [--duration T --method speed|trim [--from-center] [--max-speed 4]]
             [--aspect 16:9|9:16|1:1|4:5|W:H --fit pad|crop|blur [--width W] [--height H] [--pad-color black] [--pad-fill color|blur [--pad-blur 20]]]
             [--rotate 90|180|270] [--flip h|v] [--fps N] [-o OUT]
fit.py INPUT --aspect W:H --fit crop --crop-path FILE [--crop-path-interp step|linear] [--width W] [--height H] [--fps N] [-o OUT]
fit.py INPUT --rect W:H[:X:Y] [--fps N] [-o OUT]
             [--zoom in|out [--zoom-amount 1.3] [--zoom-start S] [--zoom-duration S] [--crop-x X] [--crop-y Y]]
```
`speed` retimes video and audio together (pitch-preserving `atempo`). For
factors above 1.15 or below 1/1.15, choose an explicit `--method speed`
or a slow-motion filter when stretching. The result reports `large_speed_change`.
An implicit large retime fails with `fit_method_required`. The separate
`--max-speed` limit still applies. For slow motion add `--smooth blend`
(frame blending, fast) or `--smooth interpolate` (motion-compensated
`minterpolate`, fluid but roughly 10-20x slower than realtime; its frames are
made at `--fps` when given, else at the source's rate). `trim` keeps
the head (or the middle with `--from-center`). `--width`/`--height` set the
output size: give one and the other follows the aspect (source aspect if
`--aspect` isn't also given); give both for an exact frame. `--rotate` applies
a new clockwise rotation (90/180/270 swap width/height for 90 and 270 — this
is separate from the rotation *metadata* fit.py already reads to size a
source correctly); `--flip h|v` mirrors the picture; both can combine, rotate
first. `--fps` forces a constant frame rate; VFR sources are conformed
automatically even without it.
`--pad-fill blur` fills the letterbox/pillarbox bars with a blurred, scaled-to-cover copy
of the frame (the look every phone editor gives landscape footage posted as a Short/Reel)
instead of the solid `--pad-color`; `--pad-blur` is the blur radius. `export.py --fit pad`
takes the same two flags. `--fit blur` (1.14) is the same fill named in one word and with the
background dimmed (`eq brightness=-0.15`) so the picture in front reads as the subject: the
whole frame is kept (nothing cropped), the borders are a blurred copy of it rather than black.
A delivery template asks for it as `"frame": {"aspect": "9:16", "fit": "blur"}`, or
`render.py --template tiktok clip.mp4 --fit blur`. The dimming is applied to SDR sources only:
an `eq` on PQ/HLG code values is not the −15 % perceptual dim it is on SDR, so an HDR source
keeps a blurred but undimmed background (and is never silently tone-mapped); `info` says so.
After a reframe (`--aspect`, `--width`, `--height`) the result's `picture` says where the
picture sits in the frame written: `{x, y, width, height}`, `frame_share` (its share of the
frame's area), `scale` (its width over the source's) and, for `--fit crop`, the source
pixels `cropped` on each side. It is measured by running the frame's own filters on a
uniform frame (no decode of the source), so a 202x360 frame holding a 202x114 picture is told
apart from a full-frame crop without a contact sheet; `subject_framing` stays unverified.
After a crop with a discarded margin, `crop_check` samples the kept source time
range and checks where luma motion falls. It uses edge detail when motion falls
below its measurement threshold. A `crop_content_off_centre` warning may suggest
`--crop-x` or `--crop-y`. An unavailable measurement reports `unmeasured`.
The warning can flag an individual sample even when most motion stayed in frame.
Use `look.py OUTPUT --at TIME` for each `crop_check.review_points[].output_time_estimate`
that is available. To compare a trimmed or retimed output with its input, extract the
source frame separately using the point's `source_time`. The window itself is data before anything
runs: `crop` (dry run, plan and result) gives `{x, y, width, height}` in source pixels and the
scaled frame's offset (#581). `--fit pad` and `--fit blur` state `placed` the same way: the picture's
`{x, y, width, height}` in the frame, `scale`, and the source size, which `picture` measures after a run.
`--crop-path FILE` (#803) moves the `--fit crop` window over time: a `detection-skill/reframe@1` document (`windows[]` of
`{t, shot, x, y, ...}`, one `window` size, `frame_size` checked against the input) or `{"width", "height", "points": [{"t", "x", "y"}]}`,
`t` in seconds on the input's clock and `x`/`y` the window's top-left in the displayed frame. The window (even size, same shape as
`--aspect`) is scaled to the output size; `--crop-path-interp linear` (default) moves between points, `step` holds the earlier one,
and two points at one time or a new reframe `shot` are a cut on one frame. A path shorter than the clip holds its first point before
`first_t` and its last after `last_t` and says so in `notes`. The result's `crop_path` is `{source, schema, points, interpolation,
window, first_t, last_t, clamped_points}` (`clamped_points` is 0: a window outside the frame is refused, `crop_path_window`, never moved;
an unreadable or empty path is `crop_path_invalid`); `crop`, `picture` and `crop_check` are not reported. It is refused beside
`--crop-x/-y`, `--rect`, `--zoom`, `--duration`, `--rotate` and `--flip`. Long paths go to ffmpeg as a `sendcmd` file, not one expression.
`--duration` on a still picture is refused (it has no length: `insert.py` makes a clip of it).
`--zoom in|out` (#647) is a timed push-in or pull-out of the delivered frame (after the
reframe, before the fades): linear from 1 to `--zoom-amount` (in; out goes back), between
`--zoom-start` (output seconds, default 0) and `--zoom-start + --zoom-duration` (default: the
end), the start zoom before and the end zoom held after, toward `--crop-x`/`--crop-y` (with
`--fit crop` the same anchor places the crop). Each frame is scaled (lanczos) and cropped back,
so every frame keeps its timestamp; the zoomed frame is the delivered one upscaled, with no
added detail. An amount of 1 or less (or one that scales the frame past 16384 px), a start at
or past the output's end, a move past it, and
`--zoom` on a still (`insert.py --zoom` animates one) are refused. The result's `zoom` reports
the move, and `zoom.check` compares the output's frame count, timestamps, duration and rate with
the source's packets; it is `measured: false` when the run also trims, retimes or regrids.

### crop.py — alias of `fit.py --rect`
```
crop.py INPUT --width W --height H [--x X --y Y | --center] [-o OUT]
crop.py INPUT --rect W:H[:X:Y] [-o OUT]
```
Since 4.19 (#683) an alias: it runs the code `fit.py --rect W:H:X:Y` runs and writes the same
file, and is left out of the tool count and `tools/list` (`alias_of: fit` in the contract).
Without `--x/--y` (or with `--center`, or `--rect W:H`) the box is centred: x = (source width -
W) / 2, rounded down. `fit.py --rect` takes no other reframe option in the same run.
Crops to a literal `{x, y, width, height}` rectangle in source pixels —
distinct from `fit.py --fit crop`, which crops to an *aspect ratio* and picks
the rectangle for you. Use this when the rectangle is already known (a
face-detection box, a saved crop, a hand-picked region). The rectangle must
lie entirely inside the source frame (after accounting for display rotation);
`--width`/`--height` must be even (4:2:0 chroma) and are refused, never
rounded, if they aren't; an odd `--x`/`--y` is taken as given. The source's
subtitle track is kept (converted to mov_text in MP4/MOV, SubRip in Matroska);
`dropped_non_av_streams: true` says a subtitle or data stream is not in the output: the
container refused it. A refused data stream (a timecode track) is retried away alone, so the
subtitles beside it stay (`non_av_streams_dropped` fallback, `dropped: ["data"]`).

### cropdetect.py — measure black bars, report the crop rectangle
```
cropdetect.py INPUT [--seconds N] [--samples N] [--limit F] [--round N] [--motion-centre]
```
Measurement only -- writes no file. Samples `--samples` windows spread
across the file (default 5, totalling `--seconds` 10s of footage) and
reports the crop rectangle FFmpeg's `cropdetect` filter found most often, as
`{x, y, width, height}` ready to hand to `fit.py --rect W:H:X:Y`. `source_width` /
`source_height` are that same displayed frame: a 90° or 270° rotation swaps
the stored size, because the filter measures the picture after ffmpeg applies
the tag. Distinct from
`fit.py --fit crop`, which crops to a target aspect ratio it computes
itself with no black-bar measurement involved. A rectangle that matches the
full source frame means no bars were found: a picture that reaches every edge
is reported as the frame itself, and `--round` (default 16) rounds a detected
crop only (1080 is not a multiple of 16). Does not decide whether
removing detected bars is wanted -- genuine letterboxed content (a
scope-ratio film in a 16:9 frame) "detects" the same way as accidental
bars; look at the frame before cropping it away. `windows` / `windows_failed`
say how many windows were sampled and how many ffmpeg could not decode (those
are skipped, with a `cropdetect_windows_failed` warning; all of them failing is
a `kind: ffmpeg` failure). `--limit` is a fraction of the top pixel code, 0..1;
`--limit 1` is written to FFmpeg as that top code (255 for an 8-bit source), since
FFmpeg reads a bare `1` as code 1.

`--motion-centre` (1.18) reports the motion centroid once per second, sampled
across the same windows: `motion_centre: [{time, x, y, x_frac, y_frac, motion}]`,
`x`/`y` in source pixels and `x_frac`/`y_frac` as a 0..1 fraction of
`source_width`/`source_height`. A frame with no measured motion in a window
reports `x`/`y`/`x_frac`/`y_frac: null` and `motion: 0`. Report only, like the
crop rectangle above -- this hands the calling agent numbers to reframe a 9:16
crop with; it never picks the subject or the crop box itself.

### deinterlace.py — deinterlace interlaced footage
```
deinterlace.py INPUT [--mode frame|field] [--parity auto|tff|bff] [--only-interlaced] [-o OUT]
```
Wraps FFmpeg's `yadif` filter. `--mode frame` (default) keeps the source
frame rate; `--mode field` emits one frame per field, doubling the output
frame rate. `--parity` overrides field order when the container gets it
wrong; `--only-interlaced` skips frames the source doesn't itself mark
interlaced. Does not detect whether the source needs deinterlacing --
that's a `look.py` judgement call (visible combing on motion).

### denoise.py — reduce video noise/grain
```
denoise.py INPUT [--strength low|medium|high] [--luma-spatial F] [--chroma-spatial F]
                  [--luma-temporal F] [--chroma-temporal F] [-o OUT]
```
Wraps FFmpeg's `hqdn3d` filter. `--strength` picks a tested preset scaling
all four of hqdn3d's spatial/temporal luma/chroma parameters together; the
four `--luma-*`/`--chroma-*` flags override any of them individually.
Heavier denoising trades fine detail for a cleaner but softer image -- for
audio noise reduction use `audio.py --denoise` instead, this tool only
touches the picture.

### redact.py — blur, pixelate, or interpolate away an exact rectangle
```
redact.py INPUT --x X --y Y --width W --height H [--mode blur|pixelate|delogo]
                 [--blur-strength N] [--block-size N] [-o OUT]
```
Same rectangle convention as `crop.py` -- the rectangle must already be
known (a saved detection box, a hand-picked region); this tool does not
locate faces, plates, logos or burned-in text itself. `--mode blur`
(default) box-blurs the rectangle; `--mode pixelate` mosaics it into
`--block-size`-px blocks, the more unmistakably-redacted look often wanted
for compliance footage. `--mode delogo` runs ffmpeg's `delogo` filter,
which fills the rectangle from the picture around it: a fixed logo or a
burned-in line that does not move. That is a border blend, not inpainting,
and a logo that travels or subtitles that change position are out of
scope. The filter reads a 1 px ring outside the box, so the box cannot
touch the frame edge, and it only interpolates 8-bit YUV (an HDR or 10-bit
source is refused; `color.py --to-sdr` first). Blur and pixelate cover the
rectangle exactly at an odd `--x`/`--y` too (on 4:2:0 the chroma sample on an
odd edge is shared with the pixel outside). The rest of the frame, and
the whole clip's timeline, are untouched -- to cover only part of the
timeline, `cut.py` the clip into segments first.

### sphere.py — flat viewport extraction from 360/spherical video
```
sphere.py INPUT [--input-projection equirect|fisheye|dfisheye|c3x2|c6x1|barrel|cylindrical|hequirect]
                 [--yaw D] [--pitch D] [--roll D] [--h-fov D] [--v-fov D]
                 [--width W] [--height H] [--interp METHOD] [--stereo mono|sbs|tb]
                 [--audio-stream N] [-o OUT]
```
Wraps FFmpeg's `v360` filter to bake out an ordinary flat clip pointed at a
fixed direction — the same "look this way" operation a VR headset or a 360
player's viewport does. `--yaw`/`--pitch`/`--roll` aim the camera (each
-180..180, default 0); `--h-fov`/`--v-fov` set how wide the view is (each
1..170; `--h-fov` defaults to 90, and without `--v-fov` the vertical view is the
one that keeps the output's pixels square, 58.7 at 90 and 1920x1080; a pair that
is not square-pixel is drawn as given and said in `notes`). `--input-projection` must match the source's own
projection (default `equirect`, the most common capture/export format) —
this tool cannot detect it from the pixels, so a wrong value produces a
distorted or garbled output, not an error. There is no subject detection or
tracking here: only the typed aim you give it. For a shot that follows a
moving subject, call this once per keyframe viewpoint from outside this
tool. `--width`/`--height` must be even (4:2:0 chroma); default 1920x1080.

### straighten.py — rotate by an arbitrary angle (horizon correction)
```
straighten.py INPUT --degrees D [--fit crop|pad] [--fill-color C] [-o OUT]
```
Distinct from `fit.py --rotate`, which only turns the picture in exact
90-degree steps -- this wraps FFmpeg's `rotate` filter for a small
corrective tilt (`--degrees`, -45..45). Rotating by a non-90-degree angle
leaves triangular gaps at the corners: `--fit crop` (default) scales up
just enough to fill the frame with no visible gap, losing a thin border of
the original picture; `--fit pad` keeps the full original picture and fills
the gaps with `--fill-color`. Does not measure the tilt itself -- give the
degrees once you can see how far off it is (a `look.py` judgement call).

### insert.py — still image to a timed silent clip
```
insert.py IMAGE --duration T [--width W] [--height H] [--fps N]
                 [--zoom in|out [--zoom-amount 1.3]] [--pan left|right|up|down] [-o OUT]
```
Produces a silent, exact-duration clip from one image. `--width`/`--height`
resolve like `fit.py`'s (one given -> the other follows the image's aspect;
both given -> exact frame, scaled to fill and centre-cropped, never
distorted). `--zoom in|out` is a Ken Burns effect: a slow linear zoom across
the whole clip, ending (zoom in) or starting (zoom out) at `--zoom-amount`
(default 1.3). `--pan` drifts the visible window across the image while
zoomed — it needs `--zoom` (panning uses the extra image area a zoom exposes).

### background.py — generate a solid-colour or gradient clip
```
background.py -o OUT --duration T --width W --height H
              [--color C | --gradient C1:C2 [--angle DEG]]
background.py -o OUT.mov --duration T --width W --height H --transparent
              [--alpha-codec prores4444|qtrle|png|vp9] [--alpha-mode straight|premultiplied]
```
No input file: ffmpeg's own `color`/`gradients` source filters generate the
clip directly. For a title-card background, a placeholder layer, or a base
for `overlay.py` to composite onto. `--width`/`--height` must be even.
`--angle DEG` (any value, 0 = left to right, 90 = top to bottom) runs the gradient from the corner
the direction starts from (C1) to the opposite one (C2).
`--transparent` writes a canvas with alpha 0 in every pixel in an alpha line:
ProRes 4444 with 16-bit alpha (default; `.mov`/`.mkv`), `qtrle` (`.mov`), `png`
(`.mov`/`.mkv`) or `vp9` (`.webm`/`.mkv`). It is the base layer
`graphics.py --keep-alpha` and `overlay.py --keep-alpha` draw one element on, for
a per-element layer with transparency. Every written frame's alpha is read back
(`alpha` step, expected 0); `--color`/`--gradient` do not apply.

### reverse.py — reverse playback
```
reverse.py INPUT [--no-audio] [-o OUT]
```
Reverses video (and audio, unless `--no-audio`) with ffmpeg's `reverse`/
`areverse` filters, which buffer the whole clip in memory — keep this to
clips it makes sense to reverse (seconds to a couple of minutes), not
something this tool limits for you. A `memory_heavy` warning says when the
decoded frames come to more than about 2 GiB (size, chroma, depth and frame
count, not the length alone).

### stabilize.py — motion stabilisation
```
stabilize.py INPUT [--shakiness 1-10] [--smoothing N] [--zoom 0-100] [-o OUT]
```
Two-pass `vidstabdetect`/`vidstabtransform`: pass 1 analyses camera motion to
a temporary transforms file (deleted after the run), pass 2 smooths and
re-renders. `--shakiness` (default 5) trades analysis time for how much
motion it looks for; `--smoothing` (default 15) is how many neighbouring
frames the camera path is averaged over; `--zoom` crops in slightly to hide
the black edges stabilizing can introduce, and is the only zoom applied (0, the
default, keeps the original framing and lets the edges show: vidstab's own
"optimal zoom" is off). Needs an ffmpeg built with
`--enable-libvidstab`; `doctor` reports this tool `usable: no` when that's
missing (a plain Homebrew ffmpeg build, for example) rather than failing at
run time. The frames keep their times, so the source's subtitle track is kept
as `crop.py` keeps it (`dropped_non_av_streams` says when it could not be).
vid.stab aborts on an RGB picture, so an RGB source (a PNG, a qtrle or
PNG-in-MOV clip) is stabilized as a YUV 4:4:4 copy (converted to BT.709 as every SDR RGB
re-encode is, or, for an HDR or BT.2020 RGB source, with the matrix its 10-bit line tags;
FFmpeg's own conversion for an SDR source on a `--codec prores` line), with a note; the
output's pixel format is the encoder line's (`probe.video.pix_fmt`).

### sequence.py — numbered/globbed image sequence to video
```
sequence.py --dir DIR --pattern "frame_%04d.png"|"*.png" --fps N
            [--start-number N] [--width W] [--height H] [-o OUT]
```
Turns a numbered or glob-matched set of still images into a video. Glob
matches are ordered naturally (`img2` before `img10`). The match
is checked on disk before ffmpeg runs (an empty match or a missing first
frame is refused here, not discovered from an opaque ffmpeg error), and every
frame is decoded once (ffprobe) before the encode. When that check completes, a
frame that is not an image it can decode (a text file named `.png`, a truncated
PNG) is refused, `kind: input`, `reason: still_unreadable`, with the frames
named. When ffprobe fails on the frame list or reads back no frame, the frames
are not checked: a note says so and the encode runs.

