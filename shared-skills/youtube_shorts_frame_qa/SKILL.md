# YouTube Shorts Frame QA

## Build to the settled template

- Read the current production rules before rendering and treat the settled Shorts A안 template as the default unless the user explicitly changes it for that video.

- Use toned down free live stock footage from Pexels as the full background and never substitute a plain card background.

- Render at 1080 by 1920 with a number count up and a translucent comparison card over the footage.

- Keep the card and subtitles at 80 percent width, centered with equal side margins.

- Place the card from 16 to 50 percent of frame height and subtitles from 54 to 66 percent of frame height.

- Keep every text element on one line inside its box and shorten the copy or reduce the font size instead of letting it wrap or clip.

## Inspect rendered frames before upload

- Extract still frames from the rendered file at the opening, at every scene change, near the middle and near the end.

- Open and visually inspect each extracted frame instead of trusting the composition code or a successful render exit code.

- Confirm that live stock footage is visibly present behind the card in every frame and that the background is not a plain solid card.

- Confirm the card and subtitle width, centering and vertical placement against the settled template.

- Confirm that count up numbers, comparison values and subtitles match the approved script and data.

- Confirm that no text wraps, clips, overlaps or sits outside its intended area.

## Block and repair failures

- Stop before upload, scheduling or any completion report when a frame fails the template check.

- Remake the Short with the live stock background and correct geometry, then extract and inspect fresh frames from the new render.

- Check the other Shorts made in the same batch and any earlier Shorts made since the template was settled when a violation is found.

- Replace or withdraw a missed earlier Short as the user directs and update the review links to the corrected version.

- Record the frame check result with the production record so a later session can see that the rendered file itself was inspected.

## Report the result

- Report completion only after the inspected frames pass every template, geometry, number and text check.

- Name any frame that could not be checked and leave the Short unuploaded until that gap is closed.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [Pexels](https://www.pexels.com/) for free live stock footage. Carry the scene subject and vertical orientation into `browser.browse` and verify the chosen clip is free to use and fills the frame without hiding the card.

## Alternatives for better results

- Build a contact sheet from the extracted frames when several Shorts are produced together so template drift across the batch is visible at a glance.

- Compare each new frame beside a frame from an approved A안 Short when the background tone or card placement looks uncertain.
