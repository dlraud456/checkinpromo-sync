# AI Video Cut Continuity QA

## Map references for every cut before generating

- Write a per-cut reference map into the generation brief before any generation, naming which character reference, scene still or age-variant still each cut connects, including cuts that connect none and why, instead of assuming a reference connected for one cut carries to the next.

- Generate and settle character reference stills first when the same person recurs, and connect them to every cut that shows that person at that age.

- Generate a new scene still first when place, costume, pose or camera side changes, and connect that still with the character reference so the model does not invent a new person for the new scene.

- Keep age variants separate. A flashback or younger or older version gets its own age-matched still, and the present-age reference stays unconnected to that cut so ages do not blend.

## Prompt for one continuous film

- Describe the wanted look positively, with live-action wording such as natural skin texture and real lens optics when the film is live action, and put exclusions only in a dedicated negative prompt field when the tool has one.

- Repeat the same style, lens, lighting and costume wording across cuts, changing only what the scene changes, so one cut does not drift into animation or illustration while the rest stay photographic.

- Write each cut as an action in phases, opening, middle and closing, with the hand and object contact named in each phase, so continuity has something concrete to hold.

- Keep foreground shoulders, arms and hands out of the frame unless that person is meant to act, because an unexplained foreground limb is where hands merge and ownership breaks.

- When narration will be laid over the picture, prompt closed mouth silent acting in every cut and check the mouth in frames, not only in the prompt.

## Inspect motion, not only stills

- Extract frames from each generated cut at the start, at every action phase change and at the end, and read them in order before delivery.

- Extract a denser run of frames around every hand and object contact, such as picking up, holding, handing over and setting down, because merges appear during the movement and hide in a contact sheet.

- Check each frame run for face and age against the reference, costume and sleeve connection, number of people and hands, which arm each hand belongs to, and whether a hand merges, duplicates or disappears.

- Check all four edges and corners of stills for watermarks and marks, not only the usual corner, before any crop is planned.

- Listen to generated audio before claiming it is clean, or say plainly that it was not listened to and what may be mixed in.

- Regenerate only the failing cut with a corrected scene still and a simpler action when a check fails, and keep the passing cuts untouched.

## Report what was actually verified

- Report per cut which references were connected, which frames were inspected and any defect left in, such as a mouth that opens, a remaining watermark or silent audio.

- Never call a cut clean from a contact sheet or a single mid-frame when the action moves hands, objects or people through the frame.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Simplify a failing action to fewer steps or a wider angle that shows both arms and sleeves, then regenerate, instead of repeating the same close-up prompt.

- Split a long action across two cuts at a natural contact point when one cut keeps breaking continuity.
