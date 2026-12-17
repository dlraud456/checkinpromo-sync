# Script reference — Silence and join

silence.py (margins, sentence pauses, cut levels, timemap, audition, filler-word lists and refusals, speech-aware) and join.py (transitions, J/L cuts, --copy, --list, silent-clip handling). Open before removing pauses/fillers or joining clips. `--help` on the script lists every flag.

### silence.py — remove dead air / jump cuts

To match the pauses in a finished reference, run `silence.py REFERENCE --extract-profile -o editor.json`.
Preview with `silence.py INPUT --profile editor.json --dry-run`, then supply `-o master.mkv` to render
and verify. [Presets, protected ranges and saved plans](../docs/contract.md#pacing-profiles-and-the-independent-master-gate).
```
silence.py INPUT [--threshold -35] [--min-silence 0.6] [--margin 0.2] [--margin-lead S] [--margin-tail S] [--min-keep 0.2] [--list]
           [--sentence-min-silence S] [--sentence-margin-tail S]  (with --words FILE or --transcribe) [--edl keep.txt] [--timemap map.json|map.csv] [--audition DIR [--audition-seconds 2]] [--speech-aware] [-o OUT]
silence.py INPUT --filler --words transcript.json [--filler-lang auto|en|ja|ko|zh|es|de|fr|pt|it|nl|pl|ru|tr]
           [--filler-words FILE] [--filler-extra W,W] [--filler-keep W,W] [--filler-pad 0.02]
           [--transcribe] [--engine auto|parakeet-mlx|parakeet.cpp|whisper.cpp|faster-whisper|openai-whisper]
           [--model MODEL] [--filler-list] [--max-cuts 400]
```
Runs `silencedetect`, keeps `--margin` seconds of air around speech (none at the start or the
end of the sound, where there is no speech to keep it for), drops
gaps shorter than `--min-silence`, and re-encodes the kept ranges the way `cut.py --segments
--accurate` does: both streams cut on the same frame times, so the sound never drifts from the
picture at the cuts, and a sound that starts late keeps its offset. `--list` prints silences, kept ranges and seconds removed
without rendering; `--edl` saves the kept ranges in `cut.py --segments` format
so the user can edit the list by hand (written once the cut is, as `--timemap` is). `--max-cuts N`
(400) refuses to render more than N removal ranges; `--list` reports them whatever their number. Quiet rooms need `--threshold -40`
to `-45`; noisy ones `-30`. Always tell the user how many seconds were removed.

**Breaths and weak word endings.** `--margin` is the padding kept on each side of every cut
(default 0.2 s since 2.22, 0.15 s before; 0.3 s for a speaker who trails off). It is kept around
silences only: a filler word's cut is the word plus `--filler-pad` (since 3.1.6). `--margin-tail`
is what is kept after speech ends and `--margin-lead` what is kept before it starts again; each
defaults to `--margin`, and the result's `margins` gives the two values used. A last syllable that
is mostly breath wants more tail than the next word wants lead (`--margin-lead 0.1 --margin-tail
0.4`). `--speech-aware` keeps the short
breaths inside a sentence and cuts only at sentence-boundary pauses. A `--threshold` set too high
(-25, say) counts a weak word ending as silence: the result then warns.

**Pauses inside a sentence and after one.** With word timings (`--words FILE` or `--transcribe`),
`--sentence-min-silence S` and `--sentence-margin-tail S` give a silence that follows a sentence
end its own floor and its own tail; every other silence keeps `--min-silence` and `--margin-tail`.
A sentence end is a transcript word whose text ends in `. ! ? 。 ！ ？ …` (also `।` and `؟`), read
from the transcript and never from the sound; the word before a silence is the last one
whose own midpoint lies before the silence's midpoint, which holds when the engine stretched a
word's timing into the pause. `--words talk.json --min-silence 0.2 --sentence-min-silence
0.3 --margin 0.1 --sentence-margin-tail 0.3` tightens pauses inside a sentence from 0.2 s and
after one from 0.3 s, leaving the sentence end more room. The result lists `silence_positions`
(`sentence_end` or `inside`, one per entry of `silences`) and `sentence` (`min_silence`,
`margin_tail`, `source`, `word_timings`, `sentence_end_words`, `silences`). With no such punctuation
in the transcript no silence is a sentence end: every one uses `--min-silence` and `--margin-tail`,
and the run warns `sentence_ends_not_found`. Not with `--speech-aware`,
which takes a sentence boundary from the pause's length instead; without a transcript the flags
are refused. With `--filler` they turn silence removal on as well (`--filler` alone removes
only the words), reading the same transcript.

**Cut levels (2.22).** Every run measures the RMS level 50 ms either side of each cut on the
source (`cut_points`: `source_time`, `output_time`, `edge` out/in, `rms_dbfs` of the loudest
channel, `null` for digital silence; the whole key is `null`, with a `cut_levels_unmeasured`
warning, when the source could not be decoded for it) and lists in `cut_warnings` the cuts whose level is within 10 dB of `--threshold`,
with a `cut_near_sound` warning. Room tone sits well below the threshold; a breath or a word's
weak tail sits just under it. This is a pointer for listening, not a verdict: `verified` is
unchanged, and filler-word cuts (which sit in sound by design) are measured but not flagged.

**`--timemap FILE` (2.22)** writes the source-to-output time map: every kept range with its
source and output times, and every removed range with the output time it was cut at. `.csv`
gives `type,source_start,source_end,output_start,output_end` rows (a removed row's two output
columns are its cut point); any other path must end in `.json`. Use it to re-time subtitles
made on the source, or to find a removed sentence again. Its times advance by the exact
lengths of the ranges the render cuts on (with a picture, each bound on its nearest frame time;
with sound alone, as asked), rounded only when written, so nothing adds up over many cuts; they
are computed, not measured on the written file. An existing map is refused without `--overwrite`,
and a missing directory or a directory at the path as `kind: input`, before anything runs (a dry
run predicts both); the map is written only after the cut is, so a failed or refused encode
leaves none. A dry run writes nothing.

**`--audition DIR` (#581)** writes, per join between two kept ranges, a short clip of the cut as
it sounds there: `--audition-seconds` (2, 0.5..10) of the range before the join and of the one
after it, each side at most its own range, joined the way the cut is (no fade, the default codec), at most 360
lines high (never enlarged), a fast small encode, `DIR/cut_000.mp4` (`.m4a` for a sound-only
cut), and `DIR/index.json` listing them: `cut_index`, `source_out`, `source_in`, `output_t`,
`clip`, `clip_source`, `join_at` (seconds into the clip) and the measured `duration` and `audio`.
The result's `audition` is the same document. `DIR` must exist; an existing clip or index is
refused without `--overwrite`. The clips come before the cut; under `--list` they are all that is rendered, so the joins
are heard before anything is cut; a range removed at the file's start or end joins nothing and
has no clip. A dry run plans the commands and writes nothing.

**`--filler` (1.17)** removes filler words as well, through the same
`keep_ranges()` graph with more, shorter ranges. It is **never**
applied without measured word timings: pass `--words` (a whisper JSON carrying
per-word `start`/`end`, or whisper.cpp's `--output-json-full` document) or `--transcribe` (the same local engine `caption.py`
uses, never required). There is no heuristic fallback — finding an "um" by
looking for short quiet blips would cut real speech, so the tool refuses
instead. `--filler-list` reports what would go and writes nothing.
Built-in lists (2.19): en, ja, ko, zh, es, de, fr, pt, it, nl, pl, ru, tr. They hold
hesitation sounds only; words that are as often content (`like`, 저, 那个, 啊, ну) are
`--filler-extra` material. Chinese and Japanese are cut only where the transcript shows
a word boundary on each side (punctuation or a 0.1 s pause), because whisper splits them
into tokens rather than words.
`filler.matched_untimed` counts listed words the transcript gives no usable
timing for (not removed, and a `filler_words_untimed` warning), and
`matched_too_long` those longer than a filler (a held vowel, kept).

Built-in lists, one per language:

| lang | words |
|---|---|
| en | um, uh, erm, hmm, mm, mhm, er, ah |
| ja | えー, えーと, えっと, あの, あのー, その, そのー, まあ, なんか |
| ko | 어, 어어, 에, 음, 음음, 으음, 흠 |
| zh | 呃, 呃呃, 嗯, 嗯嗯, 唔 |
| es | eh, este, esto, mmm |
| de | äh, ähm, hm |
| fr | euh, hein |
| pt | é, hum |
| it | ehm |
| nl | eh, ehm, uh, uhm, hm |
| pl | yy, yyy, ee, eee, em, emm, hmm |
| ru | э, ээ, эм, эмм, мм, хм |
| tr | ıı, ııı, ee, eee, hmm |

**Discourse markers are not disfluencies.** `like`, `tipo` and `cioè` are
deliberately *not* in the default lists: they are grammatical words in most
sentences, and removing them cuts meaning rather than noise — a judgement about
content, which this skill does not make. They are reachable with
`--filler-extra like`, which says so in its own `--help`. Japanese `なんか` is
in the `ja` list because leaving it out makes the flag useless for Japanese,
and it is orthographically identical to the pronoun use — so every run that
removes one warns, and `--filler-keep なんか` takes it back out. Matching is
case-folded, punctuation-stripped and whole-token only: `umbrella` survives.

Four refusals, all `kind: input`, all before any encode:

- `--filler` with neither `--words` nor `--transcribe` → names both flags.
- `--transcribe` with no engine on PATH → the same message `caption.py` gives,
  with its install lines (Parakeet and whisper engines). Engines that were found
  but did not transcribe are named instead, with why (`reason: engine_failed`,
  or `english_only` for a Parakeet engine auto passed over for `--filler-lang`
  that is not English; see `caption.py --transcribe` in `references/scripts-transcribe-graphics.md`).
- `--transcribe` where the engine runs but its build produces no word-level
  timings → names that engine, says some builds do not support word timestamps,
  and points at `--words`. (`--transcribe` drives whichever engine is installed
  with *its* word-timestamp option — whisper.cpp `--output-json-full`,
  faster-whisper `word_timestamps=True`, openai-whisper `--word_timestamps
  True` — because an SRT cannot answer this: a cue has a start and an end, a
  word does not. `--words` is the tested path and the one to prefer.)
- a transcript with segments but no word-level timings → says that cutting on
  segment boundaries would remove whole sentences, and how to re-run whisper.

Results: `filler.removed_count`, `filler.removed_seconds`, `filler.removed`
(one entry per span), `filler.lang`, `filler.list`, `filler.word_timings` and
`filler.warnings`; `--filler-lang auto` refuses (`kind: input`) a transcript in a language with no built-in list, so pass `--filler-words FILE` for it. With `--transcribe`, `filler.source` is `whisper:ENGINE` or
`parakeet:ENGINE` and `filler.transcription` says which engine, model, language
and routing made the words; with no `--filler-lang`, no detectable language and
no Whisper engine that could take it, an English-only Parakeet model is not run
and the call is refused (`reason: english_only`). The existing `removed_seconds` keeps exactly the meaning it
has always had — the seconds of **silence** this run removed, the figure the
same run would report without `--filler` — and `removed_seconds_total` is the
additive sibling covering everything that went. A filler word quiet enough to
sit inside a detected silence is merged into it rather than counted twice, so
the two figures can be equal.

**`--speech-aware` (1.18)** keeps breaths shorter than `--min-silence` when
they sit inside a sentence, and only cuts at sentence-boundary pauses
(`--min-silence` or longer). It re-runs silence detection at a much shorter
floor to measure the short gaps at all, then classifies each one: shorter than
`--min-silence` is an in-sentence breath (kept, listed in
`speech_aware.breaths`); `--min-silence` or longer is a sentence boundary (cut,
same as the plain flag). It composes with `--filler` through the same
`keep_ranges()`/`merge_spans()` pipeline the filler-inside-a-silence fix
already uses, so `--speech-aware --filler` produces one removal list. `--edl`
writes the resulting cut list exactly as it does today.

### join.py — concatenate with transitions
```
join.py CLIP1 CLIP2 [...] [--transition none|fade|dissolve|wipeleft|slideleft|fadeblack|fadewhite|circleopen]
        [--duration 0.5] [--width W --height H] [--fps N] [--fit pad|crop] [-o OUT]
join.py CLIP1 CLIP2 [...] --copy --transition none [-o OUT]
join.py CLIP1 CLIP2 [...] --transition none --audio-lead S | --audio-lag S [-o OUT]
join.py --list parts.txt [--on-missing fail|skip] [--on-silent warn|fail|skip] [--allow-silent N[,N]] [--silence-threshold -50] [...]
```
The default is `--transition none` (after 4.17.0, #681): the clips play end to end and the join is their
summed length (`expected_duration`). A crossfade is asked for by name, `--transition fade` (or
`dissolve`, `fadeblack`, ...), with `--duration` its length (default 0.5 s); `--duration` with no
`--transition` is refused (`kind: input`) rather than ignored, and with `--transition none`
named it is ignored, a non-zero value named in the result's `notes`. Up to 4.17.0 the default was a 0.5 s
`fade`, so a call with no `--transition` now writes a longer file: pass `--transition fade` for
the old output.
A still picture among the clips is refused (`kind: input`), with any `--transition` and `--copy`:
it has no length to place, and `insert.py` makes a clip of it.
`--audio-lead S` (J-cut) and `--audio-lag S` (L-cut) move each clip's sound against its picture at
every boundary, sync kept: lead = the next clip's sound starts S before its picture (picture from
S into the next clip, sound without the previous clip's last S); lag = the previous clip's sound runs
S past the picture change. S is whole frames of the output rate; the joined length is the clips'
sum less S per boundary (`expected_duration`), and the result carries `audio_lead_seconds` /
`audio_lag_seconds`. Refused (`error.reason`): with a transition (`audio_cut_transition`), with
`--copy` (`audio_cut_copy`), both together (`audio_cut_both_flags`), S under one frame or not
shorter than a clip (`audio_cut_too_long`); an audio-only join has no picture to move against.
`--copy --transition none` (2.24) joins by stream copy (the concat demuxer, `-c copy`), no
re-encode, for clips that already match: the first video and first audio stream of every clip must
have the same codec, profile, size, pixel format, frame rate, time base, sample aspect, colour
tags (matrix, range, transfer, primaries), sample rate and channels (cover art is not the video
stream) (and the same codec configuration), no clip may hide frames
before its start with an edit list, every clip must lay out its streams as the first one does
(count and order, cover art included: the concat demuxer maps by position), and in each clip
picture and sound must start, and end (start plus length), within 50 ms of each other (the demuxer starts the next clip where this one's container ends, so the shorter
stream would leave that gap). Anything else is refused before ffmpeg runs (`kind: input`,
`reason: join_copy_mismatch`, `details.clips: [{index?, path, differs}]` naming what differs).
For AAC in MP4/MOV/M4V output, the preflight also measures the leading samples to skip
on each clip after the first. A copy join can retain that padding at the seams. When the
marked padding totals more than 50 ms, the copy is refused and `details.aac_priming_ms`
reports the total. Drop `--copy` to decode each clip before joining independently encoded AAC.
The join is written beside the output and measured before it is renamed into place: its video
packet count must equal the clips' total and its video length their summed length. `mode` is
`copy`. `--copy` does not take `--width`, `--height`, `--fps`, `--sample-rate`, `--channels` or a transition, and an
audio-only join (which resamples every clip to one format) is refused with it.
`--list FILE` (2.2) reads the clips from a file, one per line in order, paths relative to the
file (blank lines and `#` comments ignored; ffmpeg's `file 'x.wav'` lines and the `ffconcat version` header accepted,
any other concat directive -- `inpoint`, `outpoint`, `duration`, the argument-free `stream` -- refused, since join.py
applies none, unless the line names a file that is there), for the
segments a TTS or render step wrote. Every input -- listed or given as arguments -- is checked
before anything runs: missing, empty (0 bytes) or unreadable as media. By default all of them
are named in one refusal (`kind: input`, `problems: [{index, path, reason}]`, nothing encoded);
`--on-missing skip` joins the usable ones and reports the rest under `skipped` (always present,
`[]` when nothing was). A list with no entries is refused as such, and a skip that leaves fewer
than two inputs is refused rather than "joining" one file. Under `--dry-run` an input that does
not exist yet is an earlier step's output, with either `--on-missing`: it stays in the plan and
is named under `pending: [{index, path}]` and in `notes` (never `skipped`). Its extension stands
in for its streams (any audio extension the skill reads, `.aiff` and `.caf` included: no
picture), so a pending `.mp4` next to measured audio is refused as the mix a real run would
refuse; `expected_duration` is null while any input is pending, and `notes` names the planned
frame, rate or xfade offsets that rest on a pending input's unmeasured placeholder.
Every existing input with an audio stream is also measured (one volumedetect pass, skipped under `--dry-run`): a peak at or below `--silence-threshold` (default -50 dBFS) is silent, the trace of a TTS
call that wrote a valid but empty file. `--on-silent warn` (default) joins it and names it under
`silent: [{index, path, peak_db, at, end}]` (`at`/`end`: where it sits in the output, seconds)
and in `notes`; `fail` refuses it in the same `kind: input` document (`silent (peak -91.0 dBFS)`);
`skip` leaves it out under `skipped`. A pause that is meant to be silent: `--allow-silent 3,7`
(1-based) joins those inputs whatever `--on-silent` says and lists them with `intended: true`,
no warning. A clip without an audio stream is never silent.
Two warnings never refuse or change the command: `short_segments: [{index, path, duration}]`
names a clip shorter than 2 frames at the join's fps (audio-only: 0.05 s), and
`duplicates: [{path, indices}]` a path listed more than once (a repeat can be intended); both
are always present (`[]` when none) and noted.
Normalises every clip to one frame size, fps, `yuv420p`, 48 kHz and one
channel layout (the widest clip's -- a 5.1 clip keeps 5.1 -- or `--channels`;
silent track generated for clips without audio), then chains `xfade` +
`acrossfade` (or `concat` for `--transition none`). Every clip has one length for picture and sound
-- the video stream's, or the audio's when it runs more than a frame longer --
and the shorter stream is padded (silence / last frame held), so every clip's
sound stays with its picture and a plain cut leaves no hole in the video. Output length = sum of clip lengths −
transition × (n−1); `verified` checks the output's video-stream length against it. With a
transition, clips must be longer than 2 × the transition. `--transition none` (the default) is a plain cut.
A subtitle/data track in the source is not carried into the retimed/concatenated
output; the result says so with `dropped_non_av_streams: true`.

