# Ebook Manuscript QA

## Establish the canonical generation

- Identify the canonical manuscript source and its current revision before editing, exporting or calling any file the latest version.

- Compare every deliverable against that source by generation, including manuscript, word processor file, ebook file and cover files.

- Treat a matching filename or recent timestamp as insufficient proof of freshness when the content may come from an older generation.

- Regenerate stale exports from the canonical source instead of patching an old export forward.

- Report the source revision and the generation of each delivered file when freshness has been questioned or versions have diverged.

## Transplant revised prose safely

- Diff an externally revised manuscript against the structured source before accepting it as a replacement.

- Move revised prose into the structured source while preserving its images, anchors, internal links, external links, captions and placement markers.

- Count images, anchors and links before and after the transplant and investigate every unexplained loss or rewrite.

- Check that external links still point to their intended destinations rather than to search wrappers, redirects or copied placeholder addresses.

- Keep the pre-transplant source recoverable until the merged manuscript passes the integrity checks below.

## Check structural integrity

- Verify that every referenced image exists, appears in the intended place and renders at the intended size in each export format.

- Verify internal anchors, appendix links and table of contents entries against the actual headings, with no duplicate numbering and no contents entry missing from the body where one is required.

- Check QR codes and map or reference links as units so labels, images and destinations stay together, display at a uniform size and fit the page without clipping.

- Inspect rendered pages or screens for heading orphans, split cards, clipped content, mid-word breaks and overflow caused by non-wrapping text.

- Balance page-break rules against reader clipping, and recheck the result in the target reader rather than trusting the source layout alone.

- Confirm the cover belongs to the current design generation and that exported cover images keep the full resolution the publication route requires.

## Validate the package and metadata

- Run the target platform validator, or the format validator it relies on, on the exact file to be uploaded before submission, and treat warnings the platform rejects on as failures.

- Check the package identifier is in the standard form the validator accepts, keep the same underlying identifier across rebuilds of the same edition while correcting only its form, and fix the build script rather than only the submitted file when it generates a malformed identifier.

- Check manifest entries for duplicate identifiers and confirm every spine item resolves to one manifest entry.

- Compare metadata against the previous published volume or edition field by field, including publisher and date, and flag every missing or differing field before submission instead of after review.

- Confirm the embedded fonts cover every script in the book and inspect rendered pages for fallback font substitution.

## Keep format specific text in its format

- Search each export for raw source markup that should have rendered, such as unconverted markdown, and for placeholder or unfinished markers.

- Search each export for text written for another format, such as print only instructions inside the ebook or ebook link instructions inside the print file, and remove it from the wrong format at the source.

- Rebuild every format that shares the corrected source and rerun the searches on the rebuilt files, because one format passing does not clear the others.

## Sweep language and notation

- Sweep each language edition for consistent range symbols, time notation, place-name forms, repeated labels and image alternative text.

- Check regional vocabulary and punctuation conventions for the intended readership rather than accepting another region's forms by default.

- Apply a notation fix across every edition and export that shares the pattern, then regenerate and recheck those files.

## Report the checks

- State plainly which checks ran on the delivered files, including the validator result, and which formats or readers remain unchecked.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Build a small automated integrity report for image, anchor and link counts when a book will pass through many editions or volumes.

- Render a short sample chapter through every export route before converting the full manuscript when layout rules are still changing.
