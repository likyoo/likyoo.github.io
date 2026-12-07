---
name: remote-sensing-atlas
description: Build or maintain a curated remote sensing paper website from a literature repository, with reliable paper identities, topic navigation, sourced reading guides, and static publishing. Use for research-library construction or scheduled literature updates.
---

# Remote Sensing Atlas

Build a useful research library whose records can be checked and updated.
Support both initial construction and incremental maintenance. Follow the
user's chosen stack, editorial scope, languages, and publication target.

## Establish the Local Contract

Read repository instructions, maintenance documents, and representative
paper records before editing. Identify the editorial source, stable paper
IDs, taxonomy, guide formats, build commands, and deployment mechanism.
Preserve existing content and unrelated working-tree changes.

For a new project, separate the editable literature list, structured
metadata and guides, and generated website. A static build is a useful
default when the library does not require accounts or server-side writes.
Do not impose this architecture on an established application.

## Discover and Select

Search the configured sources using both remote sensing task terms and
current method concepts. Useful routes include arXiv, Google Scholar,
official conference proceedings, author project pages, and topic feeds.
If a source lacks an accessible interface, use an available normal browser.

Judge candidates by their actual contribution to the repository's scope.
Example keywords are starting points, not a closed inclusion rule.
For backfilling, inspect recent relevant conferences and follow verified
references and cited-by relationships. Keep search hits, title screening,
abstract review, and full-paper reading distinct in the work record.
Related-paper recommendations are not evidence of a citation relationship.

## Normalize Without Losing Identity

Verify title, authors, identifier, date, and publication version before
merging records. Preserve an existing stable ID when adding an arXiv match
or conference version. Deduplicate papers while retaining useful topic
memberships and compatible old links.

Follow the repository's date and ordering rules. Keep first-posting dates,
venue years, and repository update dates distinct. Never invent an exact
day from a year-only source or treat submission as acceptance.

Use an understandable topic hierarchy. In this atlas, datasets and
benchmarks are ordinary subtopics within their relevant research themes;
the same navigation and sorting rules apply to all subtopics.

Record affiliations from the paper's corresponding version, publisher
front matter, or publication-specific institutional records. An author's
current profile, email domain, or acknowledged funder is not a substitute.
Retain the actual source, verification date, and evidence type.

## Acquire Guides With Provenance

Check a candidate alphaXiv page by paper identity, not HTTP status alone.
Prefer a verified corresponding alphaXiv abstract link when configured;
otherwise retain the original paper link.

When an overview exists and reuse is authorized, import the complete body
with its source attribution, language, check time, and checksums. Preserve
headings, tables, equations, figures, and citations. Sanitize imported HTML
to remove executable content without discarding scientific structure.

If a matching page has no overview and the user has authorized generation,
use the normal visible generation control. Confirm acceptance, track the
request, and recheck for a completed body. A queued animation is not a
completed guide. Respect service feedback and avoid duplicate submissions.
Record unresolved login, quota, network, or generation states for a later
run; do not interpret them as paper absence.

For this atlas, write an independent guide only after checking that alphaXiv
has no matching paper using available identifiers, DOI, title, and aliases.
Base it on the paper or author materials actually read. Explain the research
problem, method design, experiments, and interpretation at the depth the
sources support. Do not invent numbers or full-text details.

Use an existing verified translation when available; otherwise translate
faithfully into the requested language. Keep terms such as Transformer,
Agent, VLM, and LLM where translation would reduce precision. Label
independent writing and translations separately from reproduced originals.

## Keep Storage Small and Work Resumable

Avoid downloading a PDF when an existing or successfully generated overview
provides the material needed for the task. If reading the paper is necessary,
use a temporary public full-text download; omit supplementary material unless
requested. Remove task-owned PDFs and extracted-body caches after use.
Keep the metadata, published guide, source records, and checksums.

Persist pending items with their reason, last check, and next useful action.
On a later run, resume from those records and preserve previously published
content until a verified replacement is ready.

## Build the Reader Experience

Make titles, authors, affiliations, topics, years, and source links easy to
scan. Provide search, topic and subtopic filters, chronological sorting,
permanent paper pages, and language selection as required by the project.
Keep full guides separate from the initial search payload.

Use representative recent additions for update highlights; do not confuse
the maintenance date with publication recency. Preserve the previous
selection when an update adds no papers.

Match the existing visual style. Motion should support the subject without
blocking reading, keyboard use, or reduced-motion preferences. Verify
desktop and mobile layouts with actual screenshots.

## Validate and Deliver

Run the repository's catalog validation, tests, and strict build. Check
changed pages, source labels, language bodies, links, filters, and
permanent routes. For the Advanced Earth Observation repository:

```sh
python -m unittest discover -s tests -q
node --test tests/test_browser_helpers.cjs
python scripts/build_site.py
```

Commit, push, or deploy only within the user's authorized scope. Verify
the deployment result and public page when publishing is requested.
Report added and revised papers, verification results, and pending work
with concrete reasons. Keep recurring instructions focused on maintenance;
leave implementation details in the repository documentation.
