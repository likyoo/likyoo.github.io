"""Build the static homepage from the archived public site."""
from pathlib import Path
from html import escape
import json
import re
from bs4 import BeautifulSoup, Comment

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "content/original-home.html"
soup = BeautifulSoup(SOURCE.read_text(encoding="utf-8"), "html.parser")
for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
    comment.extract()
content = soup.select_one(".page__content")


def text(node):
    return node.get_text(" ", strip=True) if node else ""


def undecorated(value):
    return re.sub(r"\s+", " ", re.sub(r"[🎉🔥🏆️]", "", value)).strip()


def section(identifier):
    heading = content.find(id=identifier)
    nodes = []
    for sibling in heading.next_siblings:
        if getattr(sibling, "name", None) == "h1":
            break
        if getattr(sibling, "name", None):
            nodes.append(sibling)
    return nodes


def clean(node):
    clone = BeautifulSoup(str(node), "html.parser")
    for unwanted in clone.select("img, script, style, .show_paper_citations"):
        unwanted.decompose()
    for tag in clone.find_all():
        href = tag.get("href")
        tag.attrs = {}
        if tag.name == "font":
            tag.unwrap()
        elif tag.name == "a":
            if href and href.startswith(("https://", "http://", "mailto:")):
                tag["href"] = href
            else:
                tag.unwrap()
    result = str(clone)
    for old, new in {
        "Rmote": "Remote", "Sening": "Sensing", "survy paper": "survey paper",
        "We adapte": "We adapt", "for shot": "for short",
    }.items():
        result = result.replace(old, new)
    return result


def source_list(identifier):
    return "".join(clean(node) for node in section(identifier))


def publication_metadata(value):
    value = re.sub(r"\.{2,}", ".", value)
    result = escape(value).replace("Kaiyu Li", "<strong>Kaiyu Li</strong>")
    return re.sub(
        r"\b(ESI Highly Cited Paper|GRSL Most Cited Paper|Highly Cited Paper|Oral|Highlight)\b",
        lambda match: f'<span class="publication-distinction">{match[0]}</span>',
        result,
    )


VENUE_TOKENS = (
    "ACM MM", "ISPRS P&RS", "NeurIPS", "CVPRW", "CVPR", "ECCV", "ICCV",
    "ICML", "AAAI", "TGRS", "TIP", "GRSL", "JIG", "COMPAG", "arXiv",
)


def normalize_venue(value):
    value = re.sub(r"\s+", " ", value).strip(" .,")
    value = re.sub(r"([A-Za-z&]+)[’'](20\d\d)", r"\1 \2", value)
    value = re.sub(r"^(TGRS|TIP|GRSL)\b", r"IEEE \1", value)
    year = re.search(r"\b20(?:1\d|2\d)\b", value)
    if not year:
        return value, ""
    base = value[:year.end()].strip(" .,")
    suffix = value[year.end():].strip(" .,")
    return base, suffix


def split_citation_details(value, href=""):
    value = re.sub(r"\s+", " ", value).strip(" .,")
    notes = []
    for match in re.findall(r"\(([^()]*(?:author|leader)[^()]*)\)", value, flags=re.I):
        notes.append(match.strip())
    value = re.sub(r"\s*\([^()]*(?:author|leader)[^()]*\)", "", value, flags=re.I)
    venue_start = None
    for token in VENUE_TOKENS:
        match = re.search(rf"(?<![A-Za-z]){re.escape(token)}(?![A-Za-z])", value, flags=re.I)
        if match and (venue_start is None or match.start() < venue_start):
            venue_start = match.start()
    if venue_start is not None:
        authors = value[:venue_start].strip(" .,")
        venue_raw = value[venue_start:].strip(" .,")
    else:
        authors = value
        venue_raw = ""
    venue, suffix = normalize_venue(venue_raw)
    if suffix:
        notes.append(suffix)
    if not venue and href.startswith("https://arxiv.org/abs/"):
        year = "20" + href.split("/abs/")[1][:2]
        venue = f"arXiv {year}"
    return authors, venue, ". ".join(dict.fromkeys(n for n in notes if n))


def honors_content():
    awards = BeautifulSoup(source_list("-honors-and-awards"), "html.parser")
    for item in awards.select("li"):
        first = item.contents[0]
        if isinstance(first, str):
            first.replace_with(re.sub(
                r"^(\d{4}(?:~\d{4})?),\s*[^|]+\|\s*",
                r"\1, ", str(first), count=1,
            ))
    return str(awards)


def competitions_content():
    competitions = BeautifulSoup(source_list("-selected-competitions"), "html.parser")
    for emphasis in competitions.select("strong, b"):
        emphasis.name = "span"
        emphasis["class"] = "competition-emphasis"
    return str(competitions)


SCHOLAR = "https://scholar.google.com/citations?user=jTAxkbEAAAAJ"
TOPICS = {
    "segmentation": "Segmentation",
    "change": "Change detection",
    "semi-supervised": "Semi-supervised learning",
    "multimodal": "Multimodal",
    "agents": "Agent",
    "open-vocabulary": "Open-vocabulary",
    "mapping": "Mapping",
    "other": "Other research",
}
PUBLICATION_TOPICS = json.loads(
    (ROOT / "content/publication-topics.json").read_text(encoding="utf-8")
)
NAV = [
    ("index", "Home"), ("publications", "Publications"),
    ("experience", "Experience"), ("honors", "Honors"),
    ("services", "Services"), ("teaching", "Teaching"), ("blog", "Blog"),
]
WORKS = [
    {
        "name": "SegEarth-OV", "venue": "CVPR 2025", "distinction": "Oral",
        "image": "assets/segearth-ov-original.png",
        "description": "Training-free open-vocabulary segmentation for remote sensing images.",
        "paper": "https://arxiv.org/abs/2410.01768",
        "project": "https://likyoo.github.io/SegEarth-OV/",
        "code": "https://github.com/likyoo/SegEarth-OV",
    },
    {
        "name": "SegEarth-R1", "venue": "arXiv 2025", "distinction": "",
        "image": "assets/segearth-r1-original.png",
        "description": "Geospatial pixel reasoning with large language models.",
        "paper": "https://arxiv.org/abs/2504.09644",
        "project": "https://earth-insights.github.io/SegEarth-R1/",
        "code": "https://github.com/earth-insights/SegEarth-R1",
    },
    {
        "name": "DynamicEarth", "venue": "AAAI 2026", "distinction": "Oral",
        "image": "assets/dynamicearth-original.png",
        "description": "Open-vocabulary change detection for Earth observation.",
        "paper": "https://arxiv.org/abs/2501.12931",
        "project": "https://likyoo.github.io/DynamicEarth/",
        "code": "https://github.com/likyoo/DynamicEarth",
    },
    {
        "name": "OVEarth-Bench", "venue": "AAAI 2027", "distinction": "Oral",
        "image": "assets/ovearth-bench-pipeline.png",
        "description": "Evaluating category breadth and query diversity in open-vocabulary Earth observation.",
        "paper": "https://arxiv.org/abs/2607.27278",
        "project": "https://earth-insights.github.io/OVEarth-bench/",
        "code": "https://github.com/earth-insights/OVEarth-bench",
    },
]


def work_card(work):
    links = "".join(
        f'<a href="{work[key]}">{label}</a>'
        for key, label in [("paper", "Paper"), ("code", "Code"), ("project", "Project")]
    )
    distinction = f'<span class="distinction">{work["distinction"]}</span>' if work["distinction"] else ""
    return f"""<article class="work">
      <a class="work-image" href="{work['project']}" aria-label="{work['name']} project">
        <img src="{work['image']}" alt="{work['name']} research overview" width="640" height="360" loading="lazy">
      </a>
      <div class="work-meta">{work['venue']} {distinction}</div>
      <h3><a href="{work['project']}">{work['name']}</a></h3>
      <p>{work['description']}</p><div class="resource-links">{links}</div>
    </article>"""


news_items = section("-news")[0].find_all("li", recursive=False)
news_html = ""
for item in news_items:
    clone = BeautifulSoup(clean(item), "html.parser").li
    date = clone.find("em")
    date_text = text(date)
    if date:
        date.extract()
    body = clone.decode_contents().lstrip(" :：")
    body = re.sub(r"[🎉🔥🏆️]", "", body)
    body = body.replace("I get the National Scholarship of Ph.D, again!", "Received the National Scholarship for Doctoral Students again.")
    body = body.replace("I get the National Scholarship of Ph.D.", "Received the National Scholarship for Doctoral Students.")
    body = re.sub(r"\s+!", ".", body)
    news_html += f'<li><time>{escape(date_text)}</time><div>{body}</div></li>'

home = f"""
<section class="intro" aria-labelledby="about-title">
  <h1 id="about-title">Bio</h1>
  <p>I am a third-year Ph.D. student at <a href="https://www.xjtu.edu.cn/">Xi'an Jiaotong University</a>,
  advised by <a href="https://gr.xjtu.edu.cn/en/web/caoxiangyong">Prof. Xiangyong Cao</a>,
  <a href="https://gr.xjtu.edu.cn/en/web/dymeng">Prof. Deyu Meng</a>, and
  <a href="https://gr.xjtu.edu.cn/zhi_wang/">Prof. Zhi Wang</a>.</p>
  <p>My research focuses on open-vocabulary perception and multimodal intelligence for Earth observation.</p>
  <p class="availability"><span class="status-dot" aria-hidden="true"></span>Seeking faculty and research positions for 2027.
  <a href="mailto:likyoo@stu.xjtu.edu.cn">Get in touch <span aria-hidden="true">&rarr;</span></a></p>
</section>
<section aria-labelledby="research-title">
  <h2 id="research-title">Research Interests</h2>
  <ul class="research-list">
    <li>Open-vocabulary perception for Earth observation</li>
    <li>VLM / LLM / Agent for remote sensing</li>
  </ul>
</section>
<section aria-labelledby="news-title">
  <div class="section-heading"><h2 id="news-title">News</h2><span class="section-note">Latest updates</span></div>
  <div class="news-scroll" tabindex="0" role="region" aria-label="News archive, scroll to read older updates">
    <ul class="news-list">{news_html}</ul>
  </div>
</section>
<section aria-labelledby="work-title">
  <div class="section-heading"><h2 id="work-title">Selected Work</h2><a class="section-link" href="publications.html">More publications <span aria-hidden="true">&rarr;</span></a></div>
  <div class="work-grid">{''.join(work_card(work) for work in WORKS)}</div>
</section>
"""

# Reconstruct publications from the published DOM, including papers nested in series.
papers = []
topic = ""
for node in section("-selected-publications"):
    if node.name == "h2":
        topic = text(node).replace("Rmote", "Remote")
        continue
    if "paper-box" in node.get("class", []):
        box = node.select_one(".paper-box-text")
        for paragraph in box.find_all("p", recursive=False):
            first_link = paragraph.find("a")
            if not first_link or first_link.find("strong"):
                continue
            href = first_link.get("href", "")
            if not href.startswith("https://arxiv.org/abs/"):
                continue
            title = text(first_link)
            lines = str(paragraph).split("<br/>", 1)
            first_line = text(BeautifulSoup(lines[0], "html.parser"))
            rest = first_line.replace(title, "", 1).strip(" ()")
            badge = node.select_one(".badge")
            badge_text = text(badge)
            venue = rest or (badge_text if re.search(r"20\d\d", badge_text) else "")
            authors = undecorated(text(BeautifulSoup(lines[1], "html.parser"))) if len(lines) > 1 else ""
            links = []
            distinctions = []
            for following in paragraph.next_siblings:
                if getattr(following, "name", None) == "p":
                    if following.find("a") and not following.find("a").find("strong"):
                        break
                    if following.find("a"):
                        links += [(text(a), a.get("href")) for a in following.find_all("a") if a.get("href", "").startswith("https://") and text(a)]
                    elif not authors:
                        authors = text(following)
                    elif "ESI Highly Cited Paper" in text(following):
                        distinctions.append("ESI Highly Cited Paper")
            if distinctions and "ESI Highly Cited Paper" not in venue:
                venue += ". ESI Highly Cited Paper"
            papers.append(dict(title=title, href=href, venue=venue, authors=authors, links=links, topic=topic))
    elif node.name == "ul":
        for item in node.find_all("li", recursive=False):
            link = item.find("a")
            if not link:
                continue
            title = text(link)
            before = text(item).split(title)[0].strip(" []")
            details_node = BeautifulSoup(str(item), "html.parser").li
            details_node.find("a").decompose()
            for resource in details_node.find_all("a"):
                resource.decompose()
            for image in details_node.find_all("img"):
                image.decompose()
            for citation in details_node.select(".show_paper_citations"):
                citation.decompose()
            details = undecorated(text(details_node)).removeprefix(f"[{before}]").strip(" ,.")
            resource_links = [(text(a), a.get("href")) for a in item.find_all("a")[1:] if a.get("href", "").startswith("https://") and text(a)]
            details = re.sub(r"\s+\.", ".", details)
            authors, venue, notes = split_citation_details(
                details, link.get("href", "")
            )
            papers.append(dict(title=title, href=link.get("href", ""), venue=venue,
                               authors=authors, notes=notes, links=resource_links, topic=topic, tag=before))

unique = {}
for paper in papers:
    if paper["title"] not in unique:
        unique[paper["title"]] = paper
papers = list(unique.values())
for paper in papers:
    paper.setdefault("notes", "")
    paper["venue"], venue_notes = normalize_venue(paper["venue"])
    pending_notes = ". ".join(
        part for part in [paper["notes"], venue_notes] if part
    )
    for distinction in ("Oral", "Highlight"):
        if re.search(rf"\b{distinction}\b", pending_notes, flags=re.I):
            paper["venue"] = f"{paper['venue']} {distinction}"
            pending_notes = re.sub(rf"\b{distinction}\b", "", pending_notes, flags=re.I)
    paper["notes"] = re.sub(r"\s+", " ", pending_notes).strip(" .")
    years = re.findall(r"\b20(?:1\d|2\d)\b", paper["venue"])
    if years:
        paper["year"] = years[-1]
    elif "arxiv.org/abs/" in paper["href"]:
        paper["year"] = "20" + paper["href"].split("/abs/")[1][:2]
    else:
        paper["year"] = "Other"
papers.sort(key=lambda paper: paper["year"], reverse=True)

paper_html = ""
for paper in papers:
    links = "".join(f'<a href="{escape(href)}">{escape(label)}</a>' for label, href in paper["links"])
    metadata = " ".join([paper["authors"], paper["venue"]])
    role = ""
    if re.search(r"Kaiyu Li\s*\*?†", metadata):
        role = "Co-corresponding author" if metadata.count("†") > 1 else "Corresponding author"
    elif re.match(r"Sheng Fang,\s*Kaiyu Li\b", metadata.strip()):
        role = "First student author"
    authors_text = paper["authors"]
    details_text = paper["venue"]
    if role:
        authors_text = authors_text.replace("(Project leader)", "").strip()
        details_text = details_text.replace("(Project leader)", "").strip()
        paper["notes"] = ". ".join(dict.fromkeys(
            part for part in [paper.get("notes", ""), role] if part
        ))
    authors = publication_metadata(authors_text)
    title_html = escape(paper["title"])
    if paper["href"].startswith(("https://", "http://")):
        title_html = f'<a href="{escape(paper["href"])}">{title_html}</a>'
    venue_html = publication_metadata(details_text)
    notes_html = publication_metadata(paper.get("notes", ""))
    authors_block = f'<p class="authors">{authors}</p>' if authors else ""
    notes_block = f'<p class="publication-notes">{notes_html}</p>' if notes_html else ""
    optional_blocks = "\n    ".join(block for block in [authors_block, notes_block] if block)
    topic_keys = PUBLICATION_TOPICS[paper["title"]]
    if not topic_keys or len(topic_keys) != len(set(topic_keys)) or set(topic_keys) - TOPICS.keys():
        raise ValueError(f"Invalid topics for {paper['title']}")
    tags = "".join(f'<li>{TOPICS[key]}</li>' for key in topic_keys)
    paper_html += f"""<article class="publication" data-year="{paper['year']}" data-topics="{' '.join(topic_keys)}">
    <h2>{title_html}</h2>
    <p class="publication-venue">{venue_html}</p>
    {optional_blocks}
    <ul class="publication-topics" aria-label="Research topics">{tags}</ul>
    <div class="resource-links">{links}</div></article>"""

year_options = "".join(f'<option>{year}</option>' for year in sorted({p["year"] for p in papers}, reverse=True))
topic_options = "".join(f'<option value="{key}">{label}</option>' for key, label in TOPICS.items())
publications = f"""<header class="page-heading"><h1>Publications</h1>
<p>For a more complete publication list, please visit <a href="{SCHOLAR}">Google Scholar</a>.</p></header>
<form class="publication-filters" role="search" onsubmit="return false">
<div class="search-field"><label for="paper-search">Search publications</label><input id="paper-search" type="search" placeholder="Search title, author, or venue"></div>
<div><label for="year-filter">Year</label><select id="year-filter"><option value="">All years</option>{year_options}</select></div>
<div><label for="topic-filter">Topic</label><select id="topic-filter"><option value="">All topics</option>{topic_options}</select></div>
</form><div class="results-summary"><span id="paper-count" role="status">{len(papers)} publications</span><button id="reset-filters" type="button" hidden>Clear filters</button></div>
<div id="publication-list">{paper_html}</div><p class="empty-results" id="empty-results" hidden>No publications match these filters.</p>"""

experience = f"""<header class="page-heading"><h1>Experience</h1></header>
<section class="timeline-section"><h2>Education</h2>{source_list('-educations')}</section>
<section class="timeline-section"><h2>Research &amp; Work Experience</h2>{source_list('-work-experiences')}</section>"""
honors = f"""<header class="page-heading"><h1>Honors</h1></header>
<section class="timeline-section"><h2>Honors &amp; Awards</h2>{honors_content()}</section>
<section class="timeline-section"><h2>Selected Competitions</h2>{competitions_content()}</section>"""
student_profiles = json.loads(
    (ROOT / "content/student-profiles.json").read_text(encoding="utf-8")
)
mentoring_source = section("-co-authors")
student_items = []
for student in mentoring_source[1].find_all("a"):
    name = text(student)
    profile = student_profiles.get(name, {})
    github = student.get("href", "")
    primary = profile.get("homepage") or profile.get("scholar") or github
    name_html = f'<a href="{escape(primary)}">{escape(name)}</a>' if primary else escape(name)
    extra_links = []
    for key, label, icon in [
        ("scholar", "Google Scholar", "googlescholar"),
        ("github", "GitHub", "github"),
    ]:
        href = github if key == "github" else profile.get(key)
        if href and href != primary:
            extra_links.append(
                f'<a href="{escape(href)}" aria-label="{escape(name)} on {label}" '
                f'title="{escape(name)} on {label}"><img src="assets/icons/{icon}.svg" '
                'alt="" aria-hidden="true" width="14" height="14"></a>'
            )
    student_items.append(
        f'<li><span>{name_html}</span><span class="student-links">{"".join(extra_links)}</span></li>'
    )
mentoring = f"""<section class="mentoring" aria-labelledby="mentoring-title">
<h2 id="mentoring-title">Mentoring &amp; Collaboration</h2>{clean(mentoring_source[0])}
<ul class="student-list">{''.join(student_items)}</ul></section>"""

services = f"""<header class="page-heading"><h1>Services</h1></header>
<section><h2>Peer Review</h2>{source_list('-academic-services')}</section>
<section><h2>Invited Talks</h2>{source_list('-talks')}</section>"""
teaching = f"""<header class="page-heading"><h1>Teaching</h1></header>
<section><h2>Courses</h2><ul>
<li>Fall 2026: Teaching Assistant, Discrete Mathematics</li>
<li>Spring 2026: Teaching Assistant, Discrete Mathematics</li>
<li>Fall 2025: Teaching Assistant, Discrete Mathematics</li>
</ul></section>
{mentoring}
"""
POST_SLUG = "how-to-build-a-remote-sensing-paper-website"
POST_TITLE = "How to Build a Remote Sensing Paper Website"
POST_DESCRIPTION = (
    "How I built Research Atlas from a GitHub paper list, "
    "with search, bilingual reading guides, and twice-weekly updates. "
    "Includes the agent skill."
)
POST_ASSETS = "assets/blog/remote-sensing-paper-website"
skill_source = (ROOT / POST_ASSETS / "remote-sensing-atlas/SKILL.md").read_text(encoding="utf-8")
POST_VERSIONS = {
    f"blog/{POST_SLUG}": {
        "title": POST_TITLE,
        "description": POST_DESCRIPTION,
        "lang": "en",
    },
    f"blog/{POST_SLUG}-zh": {
        "title": "如何构造一个遥感论文网站",
        "description": "给 GitHub 上的遥感论文清单做一个网站，加入搜索、分类和中英文导读，再设置每周更新。文末附英文 agent skill。",
        "lang": "zh-CN",
    },
}
VISITOR_WIDGET = """<div class="profile-visitor" aria-label="Site visitor counter">
<script type="text/javascript" id="mapmyvisitors" src="//mapmyvisitors.com/map.js?d=PNFeb6zGTxg115_fhLLe06BTi-UCx5BDNfpD_NqTHeE&cl=ffffff&w=a"></script>
</div>"""
post_pages = {}
for route in POST_VERSIONS:
    post_source = (ROOT / f"content/{route}.html").read_text(encoding="utf-8")
    if post_source.count("{{AGENT_SKILL}}") != 1:
        raise ValueError(f"{route} must embed its downloadable skill exactly once.")
    post_pages[route] = post_source.replace("{{AGENT_SKILL}}", escape(skill_source))
blog = f"""<header class="page-heading"><h1>Blog</h1></header>
<article class="blog-entry">
<a class="blog-entry-image" href="blog/{POST_SLUG}.html" aria-label="{POST_TITLE}">
<img src="{POST_ASSETS}/atlas-home.png" alt="Research Atlas homepage with its rotating Earth and paper highlights" width="1440" height="1000"></a>
<div class="post-meta"><time datetime="2026-12-07">December 7, 2026</time><span>Research tools</span></div>
<h2><a href="blog/{POST_SLUG}.html">{POST_TITLE}</a></h2>
<p>{POST_DESCRIPTION}</p>
<div class="post-read-links"><a class="post-read-link" href="blog/{POST_SLUG}.html" lang="en" hreflang="en">Read in English <span aria-hidden="true">&rarr;</span></a>
<a class="post-read-link" href="blog/{POST_SLUG}-zh.html" lang="zh-CN" hreflang="zh-CN">阅读中文版 <span aria-hidden="true">&rarr;</span></a></div>
</article>"""

PAGES = dict(index=home, publications=publications, experience=experience, honors=honors, services=services, teaching=teaching, blog=blog)
PAGE_LABELS = dict(NAV)
PAGES.update(post_pages)
PAGE_LABELS.update({route: version["title"] for route, version in POST_VERSIONS.items()})
for name, page_content in PAGES.items():
    label = PAGE_LABELS[name]
    prefix = "../" * name.count("/")
    active_page = name.split("/")[0]
    version = POST_VERSIONS.get(name, {})
    language = version.get("lang", "en")
    description = version.get("description", "Kaiyu Li, Ph.D. student at Xi'an Jiaotong University. Open-vocabulary perception, vision-language models, and agents for remote sensing.")
    alternates = "".join(
        f'<link rel="alternate" hreflang="{value["lang"]}" href="{Path(route).name}.html">'
        for route, value in POST_VERSIONS.items()
    ) if version else ""
    navigation = "".join(f'<a href="{prefix}{key}.html"{" aria-current=\"page\"" if key == active_page else ""}>{value}</a>' for key, value in NAV)
    visitor_widget = VISITOR_WIDGET if name == "index" or name in POST_VERSIONS else ""
    document = f"""<!doctype html>
<html lang="{language}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{label} | Kaiyu Li (李开宇)</title>
<meta name="description" content="{escape(description)}">
{alternates}
<meta name="theme-color" content="#243331"><link rel="icon" href="{prefix}assets/profile-original.jpg">
<link rel="stylesheet" href="{prefix}assets/style.css"><script src="{prefix}assets/app.js" defer></script></head>
<body data-page="{name}"><a class="skip-link" href="#main">Skip to content</a>
<header class="topbar"><div class="nav-wrap"><a class="site-name" href="{prefix}index.html">Kaiyu Li<span> / 李开宇</span></a>
<button class="menu-toggle" type="button" aria-label="Open navigation" aria-expanded="false" aria-controls="site-nav"><span></span><span></span><span></span></button>
<nav id="site-nav" aria-label="Main navigation">{navigation}</nav></div></header>
<div class="layout"><aside class="profile" aria-label="Personal information">
<a href="{prefix}assets/profile-original.jpg" class="portrait-link" aria-label="View Kaiyu Li's full-resolution portrait" title="View original photo"><img class="portrait" src="{prefix}assets/profile-original.jpg" alt="Kaiyu Li speaking at a conference" width="2430" height="2341"></a>
<h2>Kaiyu Li <span>李开宇</span></h2><p class="profile-role">Ph.D. Student</p><p class="profile-university"><a href="https://www.xjtu.edu.cn/">Xi'an Jiaotong University</a></p>
<a class="profile-email" href="mailto:likyoo@stu.xjtu.edu.cn">likyoo@stu.xjtu.edu.cn</a>
<p class="profile-wechat">WeChat: likyoo7</p>
<div class="profile-links"><a href="{SCHOLAR}"><img src="{prefix}assets/icons/googlescholar.svg" alt="" aria-hidden="true" width="16" height="16">Google Scholar</a>
<a href="https://github.com/likyoo"><img src="{prefix}assets/icons/github.svg" alt="" aria-hidden="true" width="16" height="16">GitHub</a>
<a href="https://dblp.org/pid/131/2839.html"><img src="{prefix}assets/icons/dblp.svg" alt="" aria-hidden="true" width="16" height="16">DBLP</a>
<a href="https://orcid.org/0000-0002-8015-6245"><img src="{prefix}assets/icons/orcid.svg" alt="" aria-hidden="true" width="16" height="16">ORCID</a></div>{visitor_widget}</aside>
<main id="main">{page_content}</main></div>
<footer class="site-footer"><span>&copy; 2026 Kaiyu Li</span><a href="#main">Back to top &uarr;</a></footer>
</body></html>"""
    destination = ROOT / f"{name}.html"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(document, encoding="utf-8")
print(f"Built {len(PAGES)} pages; imported {len(papers)} unique publications and {len(news_items)} news entries.")
