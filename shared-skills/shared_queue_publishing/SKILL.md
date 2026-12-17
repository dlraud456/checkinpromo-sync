# Shared Queue Publishing

## Apply this correction

- Apply this amendment alongside the base social publishing skill whenever posts come from a shared queue or record that more than one actor can act on, such as a manual chat, a scheduled run, a watch job or another agent or person.

- Apply it also when the record drives later automation, so an item left marked unposted will be picked up and posted again by a later run.

- Follow the queue guide for its own field names, boards, caps and formats, and use this file only for claiming, duplicate judgment and closing the record.

## Claim the item before you publish

- Pull or read the latest shared record immediately before publishing, not the copy from when the batch was planned.

- Check both the live destination and the record for a duplicate, judging by the underlying item and not the title alone, so the same program or notice with a changed region prefix or reworded title still counts as a duplicate.

- Write a claim for each item into the shared record before the external publish step, using its existing status field where one exists and recording the item, the actor and the time.

- Push or otherwise confirm the claim is visible to the other actors before publishing, and stop that item when the record shows it already claimed or already published.

- Treat a stale claim as unknown rather than free, and check the live destination for the item before reclaiming and publishing it.

## Close each item on its own evidence

- Read each published post back as a reader sees it, checking the board, the title, image presence and order, and any link preview card the editor created on its own.

- Update the record for that item with its live URL and time right after it publishes, before moving to the next item in the batch.

- Verify the saved change itself contains every item you claim to have recorded, because a commit message or a batch summary naming an item is not proof the record holds it.

- Read the record back from its shared or remote copy after pushing, and reconcile the counts so items taken, items live and items recorded all match before reporting the batch done.

## Recover without duplicating

- Search the live destination and the record before any retry when a publish outcome is uncertain, since the first attempt may have gone live without its record.

- Keep the earliest original and delete the later copy when a duplicate is found, then clean the record so only the surviving post remains.

- Name any item that is live but unrecorded, or claimed but not live, in the report instead of folding it into a batch success claim.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Serialize manual and scheduled publishing of the same queue into separate time slots when the record cannot hold a claim other actors will see in time.

- Run the queue precheck or duplicate linter before claiming, so mechanical duplicates are filtered before any actor spends a publish step on them.
