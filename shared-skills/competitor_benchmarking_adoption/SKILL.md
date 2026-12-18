# Competitor Benchmarking Adoption Report

## Fix the ranking and eligibility first

- State the ranking metric before collecting, and name the proxy plainly when the asked metric is not public, such as cumulative visitors standing in for views, with the limit that follows from it.

- Write the eligibility filters into the brief, such as personal rather than institutional, currently active with a last-post date, minimum size and similar character, and fold in filters the user adds mid-run without restarting the whole brief.

- Record the size, last activity and ranking value for every selected entity from a page actually read, and mark any value that could not be read as unconfirmed instead of estimating it.

## Collect the same sample from each entity

- Take the same number of recent items from every entity and read them against one schema covering boards or categories, title pattern, opening, structure, tone and endings, tables and images, trust devices, closing, publishing habit and reader response.

- Pilot one entity end to end first, then raise parallel work only while the host answers normally, and keep parallel page opens against one host low enough to stay under its rate limit.

- Stop opening pages on a host that returns a rate limit, without retrying through another tool or route, and record exactly which entities and items were left unread.

- Keep a coverage ledger per entity counting items whose bodies were read, items seen as title or listing only, and items inaccessible, and carry that ledger into the report.

## Compare and argue the adoption case

- Compare each pattern found against the current work as it actually runs, rule by rule, instead of against an idealized version of it.

- Sort every candidate change into adopt, conditional adopt or reject, with the evidence from the sample and the cost or risk of taking it.

- Name where the current work is already stronger than the benchmark set and argue for keeping those points, with the same evidence standard as the proposed changes.

- Add a whitespace check when the user asks for one, separating proven elsewhere and absent nearby from merely not found in search, and never claim absence from a search that returned nothing.

- Change no guide, rule or schedule from the report until the user picks the items to adopt.

## Report coverage honestly

- Make the headline count match the ledger, so a sample partly read from titles is reported as bodies read out of total, never as the full sample analyzed.

- Put the metric proxy, the eligibility filters and the unread remainder at the top of the report, before the findings they limit.

- Deliver the report file itself with the message, and keep the chat summary to the strongest findings and the decision the user owes.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Shrink the per-entity sample and read every body fully when the host rate-limits, instead of widening the sample into title-only coverage.

- Revisit the unread entities after the limit lifts only when their patterns could change an adoption decision, and say which decision waits on them.
