# Kaiyu Li's Homepage

Static academic website with seven pages: Home, Publications, Experience,
Honors, Services, Teaching, and Blog.

Open `index.html` directly in a browser. No server or JavaScript framework is
required. Navigation and page content work without JavaScript.

The local preview is available at `http://127.0.0.1:8765/` while the preview
process is running. To restart it, run `python scripts/preview.py`. This
server exposes only generated HTML and the assets directory.

## Content

- `scripts/build.py`: shared layout, homepage copy, and page definitions.
- `content/original-home.html`: snapshot of the existing public homepage.
- `content/publication-topics.json`: topic lists keyed by publication title;
  each publication can have multiple topics.
- `content/student-profiles.json`: verified student homepages and Google Scholar
  profiles used in the Teaching mentoring list, with verification sources.
- `content/blog/`: article source fragments rendered with the shared site layout.
- `assets/blog/remote-sensing-paper-website/`: Research Atlas screenshots,
  architecture and maintenance diagrams, and the downloadable agent skill.
- `assets/style.css`: responsive visual styles.
- `assets/app.js`: mobile navigation and publication filters.
- `assets/`: locally stored research figures and profile photo.

To rebuild the HTML, run `python scripts/build.py`. The build requires
Beautiful Soup (`beautifulsoup4`). The generated site itself has no package or
CDN dependencies.

When adding a publication, add its topics to `content/publication-topics.json`.
Topic keys and display labels are defined in `TOPICS` in `scripts/build.py`.

Publication records, experience, awards, service, and talks are imported from
the archived homepage. Review imported metadata before publishing. Teaching
lists the user-provided Discrete Mathematics teaching assistant appointments
(Fall 2025, Spring 2026, Fall 2026). Blog includes "How to Build a Remote Sensing
Paper Website" at `blog/how-to-build-a-remote-sensing-paper-website.html`,
with a Chinese version at `blog/how-to-build-a-remote-sensing-paper-website-zh.html`.
Both versions link to each other and embed the same English
`remote-sensing-atlas/SKILL.md` directly at build time, so their displayed
and downloadable skill instructions stay identical.
No CV file was available, so there is no placeholder download link.

The site is published as static HTML from the repository root. `.nojekyll`
disables the previous Jekyll build for this layout.

The portrait and research images named `*-original.*` are unmodified files
downloaded from this repository's original `images/` directory. The portrait
uses CSS framing; clicking it opens the full-resolution original. The
OVEarth-Bench pipeline image was provided separately by the site owner.
