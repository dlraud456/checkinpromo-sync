# Longform Narration Voice QA

## Prove the voice stays identical across calls

- Treat any narration longer than one synthesis call as a voice consistency problem first and a writing problem second.

- Assume a generative TTS voice can drift in timbre, speed and pitch between calls even when the same voice name is requested every time.

- Refuse to trust a voice label, a quality tier name or a description such as calm and low pitched as proof of consistency.

- Test each candidate engine and voice before full synthesis by calling it twice with the same passage and comparing the two outputs.

- Prefer a deterministic voice whose repeated calls return identical or near identical audio over a generative voice that sounds better in one sample.

- Test the split case as well by synthesizing one passage in two calls, joining the halves and comparing length, loudness and tone against a single call of the same passage.

- Reject a candidate whose split join changes length by more than about one percent or whose boundary is audible, and do not try to rescue it with larger chunks or retries.

- Give the user short samples of the surviving candidates, including a split joined sample, and let the user choose before the full episode is synthesized.

## Lock the exact production settings

- Record the chosen engine, model, exact voice name, speaking rate, pitch and loudness target in the production record once the user approves a sample.

- Write the same locked settings into every place that can generate the series, including scheduled jobs and pipeline documents, so a later run cannot fall back to an older voice.

- Reuse the locked settings for every episode and every short form version of the same series unless the user explicitly changes the voice.

- Flag any licensing or terms risk of an unofficial free TTS route before using it for a monetized or long lived series, and prefer an official route when the user wants durable rights.

## Synthesize and check every boundary

- Split the final script at sentence or paragraph boundaries within the engine limit and keep a chunk list with each chunk text and its measured duration.

- Measure speaking speed per chunk from the actual audio and investigate any chunk that sits far from the episode median before joining.

- Normalize loudness across the joined episode to the recorded target and confirm the final integrated loudness from the rendered file.

- Listen across every chunk boundary in the joined audio, or inspect a short clip spanning each boundary, instead of trusting identical request parameters.

- Block upload and completion claims when a boundary changes voice, speed or pitch, and remake the whole episode on a proven deterministic voice rather than patching single chunks from a drifting engine.

- Derive chapter timestamps and any scene timing from measured audio durations, never from script length estimates.

## Attach subtitles and sweep changed facts

- Build the subtitle file from the final approved script and the measured chunk timings instead of relying on platform auto captions, which mishear names and numbers.

- Break subtitle lines by word units so an opening quote or bracket never sits alone at the end of a line.

- Check that subtitle cue count, first cue and last cue match the rendered episode length before upload.

- Sweep every surface that repeats a changed fact, including the spoken closing line, the description and channel text, so a schedule or title change cannot survive in the audio after the text is fixed.

## Report the result

- Report the engine and voice used, the split call test result, the boundary check result and the measured loudness and duration with the delivery.

- Name any boundary or surface that could not be checked and leave the episode unuploaded until that gap is closed.

## Available connectors

- [Gemini](~/workspace/custom-connectors/custom.gemini/CONNECTOR.md) for the registered Gemini API route, whose generative TTS still needs the split call test above before longform use.

- [YouTube Data API](~/workspace/custom-connectors/custom.youtube/CONNECTOR.md) for uploading the checked episode and its subtitle file.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Keep the split joined sample beside the production record so a future voice or engine change can be compared against the approved sound.

- Automate the per chunk speed and loudness measurements in a small script when the series publishes on a schedule, and keep the listening check at boundaries as the final gate.
