#!/usr/bin/env python3
"""Build the GitHub Pages site from book/content/*.typ.

The Typst content files are the source of truth. This script generates every
HTML page in docs/, including index.html, 404.html, robots.txt and
sitemap.xml, so the website and book stay aligned.
"""

from __future__ import annotations

import html
import re
import shutil
import subprocess
from urllib.parse import urlparse
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "book" / "content"
DOCS = ROOT / "docs"
BOOK_ASSETS = ROOT / "book" / "assets"
DOCS_ASSETS = DOCS / "assets"

SITE_URL = "https://tossatree.com/cp-website"
SITE_TITLE = "คู่มือโอลิมปิกคอมพิวเตอร์"
SITE_TAGLINE = "Computer Olympiad Guide for Thai High School Students"
DEFAULT_DESCRIPTION = "คู่มือการเขียนโปรแกรมเชิงแข่งขันสำหรับนักเรียนไทย สรุปอัลกอริทึมและโครงสร้างข้อมูลตั้งแต่พื้นฐานจนถึงระดับสูง พร้อมโจทย์ฝึกฝนจาก CSES และ programming.in.th"

KATEX_VERSION = "0.16.47"
KATEX_INTEGRITY = {
    "css": "sha384-nH0MfJ44wi1dd7w6jinlyBgljjS8EJAh2JBoRad8a3VDw2K69vfaaqm4WnR+gXtA",
    "js": "sha384-CwjPRVHTvLiMBFjEoij+QZViMV5rhTOIp7CJzl24JEqpRDA1sJFHVXXLURktbYYp",
}

PDF_URL = "https://tossatree.com/assets/pdf/comp_book.pdf"

# Fixed rather than today's year: a build-date value makes CI's committed-docs check
# fail every January 1st.
COPYRIGHT_YEARS = "2023-2026"

SECTIONS = [
    (
        "เริ่มต้น",
        "Course orientation",
        [("0000_competitive-programming-starter", "โครงสร้างเนื้อหาการสอน")],
    ),
    (
        "ค่าย 1: Programming Basics",
        "C++ syntax, STL basics, functions, and recursion",
        [
            ("1003_syntax", "C++ Syntax"),
            ("1002_stl", "Standard Template Library"),
            ("1005_function", "Function"),
            ("1004_recursion", "Recursion"),
        ],
    ),
    (
        "ค่าย 2: Data Structures",
        "Core structures and complexity analysis",
        [
            ("1001_basic", "การเขียนโปรแกรมเชิงแข่งขัน"),
            ("2005_big-o-notation", "Big O Notation"),
            ("2010_stack-queue", "Stack and Queue"),
            ("2001_linked-list", "Linked List"),
            ("2002_dynamic-array", "Dynamic Array"),
            ("2004_binary-tree", "Binary Tree"),
            ("2008_heap", "Heap"),
            ("2006_priority-queue", "Priority Queue"),
            ("2003_binary-search-tree", "Binary Search Tree"),
            ("2007_set-map", "Set and Map"),
            ("2000_graph-structure", "Graph Structure"),
            ("2011_hash-table", "Hash Table"),
            ("2009_review", "Review"),
        ],
    ),
    (
        "ต่อยอด: Algorithms",
        "Greedy, search, dynamic programming, divide and conquer, and graph algorithms",
        [
            ("3000_greedy-algorithm", "Greedy Algorithm"),
            ("3001_array-manipulation", "Array Manipulation"),
            ("3002_search", "Search"),
            ("3003_dynamic-programming", "Dynamic Programming"),
            ("4000_dp", "Dynamic Programming Advanced"),
            ("3004_adhoc", "Ad-hoc Problems"),
            ("3005_divide-conquer", "Divide and Conquer"),
            ("3100_graph-algorithm", "Graph Algorithm"),
            ("3101_topo-sort", "Topological Sort"),
            ("3102_path-circuit", "Path and Circuit"),
            ("9000_resources", "Resources"),
        ],
    ),
    (
        "ค่าย สสวท.: IOI Training Camp",
        "Advanced topics after POSN and TOI: data structures, DP optimization, and flow",
        [
            ("5000_advanced-data-structures", "Advanced Data Structures"),
            ("5001_dp-optimization", "DP Optimization"),
            ("5002_flow-matching-fpt", "Max Flow, Matching, and FPT"),
        ],
    ),
]

# Sections whose chapters are broad enough that the home page lists each chapter's topics.
TOPIC_SECTIONS = {"ค่าย สสวท.: IOI Training Camp"}
TOPIC_SKIP_PREFIXES = ("โจทย์ฝึกฝน", "อ่านเพิ่ม")

# Headings that repeat across chapters and say nothing about the topic in search results.
SEARCH_SKIP_LABELS = {
    "คำอธิบาย", "หลักการ", "แนวคิด", "ตัวอย่าง", "ลองคิด", "เฉลย", "เพิ่มเติม", "ข้อสังเกต",
    "ข้อควรระวัง", "ข้อผิดพลาดที่พบบ่อย", "แบบฝึกหัด", "เปรียบเทียบ", "เลือกใช้อะไรดี",
    "Implementation", "Operations", "Motivation problem", "Example", "Idea", "Type",
}
# Abbreviations students type that do not appear in the title or heading itself.
SEARCH_ALIASES = {
    "Standard Template Library": "stl",
    "Big O Notation": "time complexity",
    "Priority Queue": "pq",
    "Binary Search Tree": "bst",
    "Dynamic Programming": "dp",
    "Dynamic Programming Advanced": "dp",
    "Union-Find (Disjoint Set Union)": "dsu",
}

ORDER = [item for _, _, items in SECTIONS for item in items]
SECTION_OF = {slug: section_title for section_title, _, items in SECTIONS for slug, _ in items}

KATEX_HEAD = f"""    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@{KATEX_VERSION}/dist/katex.min.css" integrity="{KATEX_INTEGRITY['css']}" crossorigin="anonymous">
    <script defer src="https://cdn.jsdelivr.net/npm/katex@{KATEX_VERSION}/dist/katex.min.js" integrity="{KATEX_INTEGRITY['js']}" crossorigin="anonymous"></script>
    <script>
        // pandoc --katex leaves raw TeX in .math spans; render them once KaTeX loads.
        document.addEventListener('DOMContentLoaded', () => {{
            document.querySelectorAll('.content .math').forEach((el) => {{
                katex.render(el.textContent, el, {{
                    displayMode: el.classList.contains('display'),
                    throwOnError: false,
                }});
            }});
        }});
    </script>"""

COPY_BUTTON_SCRIPT = """    <script>
        document.querySelectorAll('.content pre').forEach((pre) => {
            if (!navigator.clipboard) return;
            const code = pre.querySelector('code');
            const text = (code || pre).textContent;
            const button = document.createElement('button');
            button.type = 'button';
            button.className = 'copy-btn';
            button.textContent = 'คัดลอก';
            button.addEventListener('click', () => {
                navigator.clipboard.writeText(text).then(() => {
                    button.textContent = 'คัดลอกแล้ว';
                    setTimeout(() => { button.textContent = 'คัดลอก'; }, 1500);
                }, () => { button.textContent = 'คัดลอกไม่สำเร็จ'; });
            });
            pre.appendChild(button);
        });
    </script>"""

SEARCH_SCRIPT = """    <script>
        const searchInput = document.getElementById('topic-search');
        const results = document.getElementById('search-results');
        const items = Array.from(results.querySelectorAll('li:not(.search-empty)'));
        const emptyItem = results.querySelector('.search-empty');
        const maxResults = 10;
        const update = () => {
            const words = searchInput.value.toLowerCase().split(/[\\s-]+/).filter(Boolean);
            results.hidden = words.length === 0;
            let visible = 0;
            items.forEach((item) => {
                const show = visible < maxResults && words.every((word) => item.dataset.title.includes(word));
                item.hidden = !show;
                if (show) visible += 1;
            });
            emptyItem.hidden = visible !== 0;
        };
        searchInput.addEventListener('input', update);
        searchInput.addEventListener('keydown', (event) => {
            if (event.key !== 'Enter' || event.isComposing || results.hidden) return;
            const first = items.find((item) => !item.hidden);
            if (first) first.querySelector('a').click();
        });
        // Browsers restore the typed query on back navigation without firing input.
        window.addEventListener('pageshow', update);
        document.addEventListener('keydown', (event) => {
            if (event.key === '/' && event.target !== searchInput && !event.metaKey && !event.ctrlKey && !event.altKey) {
                event.preventDefault();
                searchInput.focus();
            }
        });
    </script>"""


def promote_headings(fragment: str) -> str:
    """Lesson files start at `==`; promote so the lesson title is the page's <h1>."""
    return re.sub(r"<(/?)h([2-6])\b", lambda m: f"<{m.group(1)}h{int(m.group(2)) - 1}", fragment)


def add_image_alt(fragment: str) -> str:
    """Use each figure's caption as the alt text of its image."""

    def repl(match: re.Match[str]) -> str:
        figure = match.group(0)
        caption = re.search(r"<figcaption>(.*?)</figcaption>", figure, re.S)
        if not caption or " alt=" in figure:
            return figure
        text = html.unescape(re.sub(r"<[^>]+>", "", caption.group(1)))
        text = re.sub(r"\s+", " ", text).strip()
        return re.sub(r"<img\b", lambda _: f'<img alt="{html.escape(text, quote=True)}"', figure, count=1)

    return re.sub(r"<figure\b.*?</figure>", repl, fragment, flags=re.S)


def resource_label(url: str) -> str:
    host = urlparse(url).netloc.removeprefix("www.")
    known = {
        "visualgo.net": "VisuAlgo interactive visualization",
        "csacademy.com": "CS Academy interactive lesson",
        "redblobgames.com": "Red Blob Games interactive guide",
        "cp-algorithms.com": "CP-Algorithms reference",
        "upload.wikimedia.org": "Wikimedia Commons visual reference",
        "media.geeksforgeeks.org": "GeeksforGeeks visual reference",
        "cdn.programiz.com": "Programiz visual reference",
    }
    return known.get(host, f"External reference: {host}")


def enhance_resource_paragraphs(fragment: str) -> str:
    before_footnotes, sep, after_footnotes = fragment.partition('<section id="footnotes"')

    def repl(match: re.Match[str]) -> str:
        url = html.unescape(match.group(1))
        label = resource_label(url)
        escaped_url = html.escape(url, quote=True)
        escaped_label = html.escape(label)
        if re.search(r"\.(png|svg|jpe?g|gif|webp)(?:[?#].*)?$", url, flags=re.I):
            return (
                '<figure class="external-figure">'
                f'<a href="{escaped_url}" target="_blank" rel="noopener">'
                f'<img src="{escaped_url}" alt="{escaped_label}" loading="lazy">'
                "</a>"
                f"<figcaption>{escaped_label}. Source: <a href=\"{escaped_url}\" target=\"_blank\" rel=\"noopener\">{html.escape(urlparse(url).netloc)}</a></figcaption>"
                "</figure>"
            )
        if any(host in url for host in ("visualgo.net", "csacademy.com", "redblobgames.com")):
            return (
                f'<p><a class="resource-card" href="{escaped_url}" target="_blank" rel="noopener">'
                f"<strong>{escaped_label}</strong><span>{html.escape(urlparse(url).netloc)}</span></a></p>"
            )
        return match.group(0)

    before_footnotes = re.sub(
        r'<p><a\s+href="([^"]+)">https?://[^<]+</a></p>',
        repl,
        before_footnotes,
        flags=re.S,
    )
    return before_footnotes + (sep + after_footnotes if sep else "")


def render_content(path: Path) -> str:
    result = subprocess.run(
        # --katex keeps raw TeX in .math spans on both pandoc 3.10 and 3.11+.
        ["pandoc", "-f", "typst", "-t", "html", "--katex", str(path)],
        cwd=ROOT,
        check=False,  # handled below so pandoc's stderr reaches the user
        text=True,
        capture_output=True,
    )
    if result.returncode != 0:
        raise SystemExit(f"error: pandoc failed on {path.name}:\n{result.stderr}")
    fragment = add_image_alt(promote_headings(result.stdout))
    fragment = fragment.replace("../assets/", "assets/")
    fragment = fragment.replace("book/assets/", "assets/")
    fragment = re.sub(r'src="[^"]*/book/(?:content/)?assets/', 'src="assets/', fragment)
    fragment = re.sub(r'<div class="sourceCode"[^>]*>\s*(<pre[^>]*>)', r"\1", fragment)
    fragment = re.sub(r"</pre>\s*</div>", "</pre>", fragment)
    fragment = enhance_resource_paragraphs(fragment)
    return embed_widgets(fragment)


# Emitted by #widget(...) in book/content/widgets.typ; see that file.
WIDGET_MARKER = re.compile(r"<p>▶ Interactive: <code>([a-z0-9-]+)</code>.*?</p>", re.DOTALL)


def embed_widgets(fragment: str) -> str:
    names: list[str] = []

    def repl(match: re.Match[str]) -> str:
        name = match.group(1)
        if not (BOOK_ASSETS / "widgets" / f"{name}.js").exists():
            raise SystemExit(f"error: widget '{name}' has no book/assets/widgets/{name}.js")
        if name not in names:
            names.append(name)
        return (
            f'<div class="widget" data-widget="{name}">'
            "<noscript><p>เปิด JavaScript เพื่อใช้งานแบบฝึกโต้ตอบนี้</p></noscript></div>"
        )

    fragment = WIDGET_MARKER.sub(repl, fragment)
    scripts = "".join(f'\n<script defer src="assets/widgets/{name}.js"></script>' for name in names)
    return fragment + scripts


def slugify(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text).strip().lower()
    text = re.sub(r"[^\wก-๙]+", "-", text, flags=re.UNICODE)
    return text.strip("-") or "section"


def add_heading_anchors(fragment: str) -> tuple[str, list[tuple[str, str]], list[tuple[str, str]]]:
    """Return the fragment, its h2 sections, and every heading worth searching for."""
    used: dict[str, int] = {}
    sections: list[tuple[str, str]] = []
    searchable: list[tuple[str, str]] = []

    def repl(match: re.Match[str]) -> str:
        tag, attrs, inner = match.group(1), match.group(2), match.group(3)
        label = re.sub(r"<[^>]+>", "", html.unescape(inner)).strip()
        id_match = re.search(r'id="([^"]+)"', attrs)
        if id_match:
            section_id = id_match.group(1)
        else:
            base = slugify(inner)
            count = used.get(base, 0)
            used[base] = count + 1
            section_id = base if count == 0 else f"{base}-{count + 1}"
            attrs = f'{attrs} id="{section_id}"'
        anchor = f'<a class="heading-anchor" href="#{section_id}" aria-hidden="true" tabindex="-1">#</a>'
        if tag == "h2":
            sections.append((section_id, label))
        if (
            tag in ("h2", "h3")
            and 'class="math' not in inner
            and label not in SEARCH_SKIP_LABELS
            and not label.startswith(TOPIC_SKIP_PREFIXES)
        ):
            searchable.append((section_id, label))
        return f"<{tag}{attrs}>{inner}{anchor}</{tag}>"

    fragment = re.sub(r"<(h[1-4])([^>]*)>(.*?)</\1>", repl, fragment, flags=re.S)
    return fragment, sections, searchable


def insert_lesson_toc(fragment: str, sections: list[tuple[str, str]]) -> str:
    if len(sections) < 3:
        return fragment
    match = re.search(r"<h1[^>]*>.*?</h1>", fragment, re.S)
    if not match:
        return fragment
    links = "\n".join(
        f'                    <li><a href="#{section_id}">{html.escape(label)}</a></li>'
        for section_id, label in sections
    )
    toc = f"""
            <nav class="lesson-toc" aria-label="สารบัญในบทเรียน">
                <p class="lesson-toc-title">ในบทนี้</p>
                <ul>
{links}
                </ul>
            </nav>"""
    return fragment[: match.end()] + toc + fragment[match.end() :]


def page_description(fragment: str) -> str:
    match = re.search(r"<p>(.*?)</p>", fragment, re.S)
    text = ""
    if match:
        text = re.sub(r"<[^>]+>", "", match.group(1))
        text = html.unescape(text)
        text = text.replace(r"\rightarrow", "→")
        text = re.sub(r"\\(?:left|right)\b", "", text)
        text = re.sub(r"\s+", " ", text).strip()
    if len(text) < 20:
        text = DEFAULT_DESCRIPTION
    if len(text) > 157:
        text = text[:157].rsplit(" ", 1)[0] + "…"
    return text


def page_head(title: str, description: str, canonical: str | None = None, with_math: bool = False) -> str:
    canonical_html = f'    <link rel="canonical" href="{html.escape(canonical, quote=True)}">\n' if canonical else ""
    og_url = f'    <meta property="og:url" content="{html.escape(canonical or SITE_URL, quote=True)}">\n' if canonical else ""
    katex = KATEX_HEAD + "\n" if with_math else ""
    return f"""    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{html.escape(description, quote=True)}">
    <meta name="theme-color" content="#253241">
    <meta property="og:type" content="website">
    <meta property="og:site_name" content="{SITE_TITLE}">
    <meta property="og:locale" content="th_TH">
    <meta property="og:title" content="{html.escape(title, quote=True)}">
    <meta property="og:description" content="{html.escape(description, quote=True)}">
{og_url}{canonical_html}    <link rel="icon" type="image/svg+xml" href="assets/favicon.svg">
    <title>{html.escape(title)}</title>
    <link rel="stylesheet" href="style.css">
{katex}"""


def header_html() -> str:
    return f"""    <a class="skip-link" href="#main-content">ข้ามไปยังเนื้อหา</a>
    <header>
        <p class="site-title"><a href="index.html">{SITE_TITLE}</a></p>
        <p class="site-tagline">{SITE_TAGLINE}</p>
    </header>"""


def footer_html() -> str:
    return f"""    <footer>
        <p>&copy; {COPYRIGHT_YEARS} Computer Olympiad Guide | เนื้อหาจากประสบการณ์การสอนค่าย สอวน.</p>
        <p>เนื้อหาใช้สัญญาอนุญาต <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" target="_blank" rel="license noopener">CC BY-NC-SA 4.0</a> | โค้ดใช้ <a href="https://github.com/tj-14/cp-website/blob/main/LICENSE" target="_blank" rel="noopener">MIT License</a></p>
        <p>สนามฝึกซ้อม: <a href="https://programming.in.th/" target="_blank" rel="noopener">programming.in.th</a> | <a href="https://cses.fi/problemset/" target="_blank" rel="noopener">CSES Problem Set</a></p>
    </footer>"""


def copy_assets() -> None:
    if DOCS_ASSETS.exists():
        shutil.rmtree(DOCS_ASSETS)
    if BOOK_ASSETS.exists():
        shutil.copytree(BOOK_ASSETS, DOCS_ASSETS)


def page_nav(index: int) -> str:
    prev_html = ""
    next_html = ""
    if index > 0:
        slug, title = ORDER[index - 1]
        prev_html = f'<a href="{slug}.html" class="prev">{html.escape(title)}</a>'
    if index < len(ORDER) - 1:
        slug, title = ORDER[index + 1]
        next_html = f'<a href="{slug}.html" class="next">{html.escape(title)}</a>'
    return f"""            <nav class="page-nav" aria-label="บทก่อนหน้าและบทถัดไป">
                {prev_html}
                {next_html}
            </nav>"""


def site_nav(current_slug: str) -> str:
    groups = []
    for section_title, _, items in SECTIONS:
        links = []
        for slug, title in items:
            active = ' aria-current="page"' if slug == current_slug else ""
            links.append(f'                <li><a href="{slug}.html"{active}>{html.escape(title)}</a></li>')
        groups.append(
            f"""            <section>
                <h2>{html.escape(section_title)}</h2>
                <ul>
{chr(10).join(links)}
                </ul>
            </section>"""
        )
    # Open by default so the nav works without JavaScript; the inline script collapses it
    # on phone widths before first paint so lessons are not pushed below ~35 links.
    return f"""        <nav class="site-nav" aria-label="สารบัญหลัก">
            <details class="site-nav-menu" open>
            <summary>สารบัญบทเรียน</summary>
            <a class="site-nav-home" href="index.html">ภาพรวมหลักสูตร</a>
{chr(10).join(groups)}
            </details>
            <script>
                if (matchMedia('(max-width: 768px)').matches) {{
                    document.currentScript.previousElementSibling.open = false;
                }} else {{
                    // Bring the current chapter into view when the list is taller than the screen.
                    const nav = document.currentScript.parentElement;
                    const current = nav.querySelector('[aria-current="page"]');
                    if (current) nav.scrollTop = current.offsetTop - nav.clientHeight / 2;
                }}
            </script>
        </nav>"""


def wrap_page(
    slug: str,
    title: str,
    content: str,
    nav: str,
    description: str,
    with_math: bool,
) -> str:
    head = page_head(
        f"{title} | {SITE_TITLE}",
        description,
        canonical=f"{SITE_URL}/{slug}.html",
        with_math=with_math,
    )
    return f"""<!DOCTYPE html>
<html lang="th">
<head>
{head}</head>
<body>
{header_html()}

    <div class="container page-layout">
{site_nav(slug)}
        <main id="main-content" tabindex="-1">
            <div class="breadcrumb">
                <a href="index.html">← กลับสู่หน้าหลัก (Back to Home)</a>
            </div>

            <article class="content">
{content}
{nav}
            </article>
        </main>
    </div>

{footer_html()}

{COPY_BUTTON_SCRIPT}
</body>
</html>
"""


def topic_list(slug: str, topics: list[tuple[str, str]]) -> str:
    links = "".join(
        f'<li><a href="{slug}.html#{section_id}">{html.escape(label)}</a></li>'
        for section_id, label in topics
        if not label.startswith(TOPIC_SKIP_PREFIXES)
    )
    return f'<ul class="topic-list">{links}</ul>' if links else ""


def search_item(href: str, label: str, context: str) -> str:
    keywords = f"{label} {context} {SEARCH_ALIASES.get(label, '')}".lower().strip()
    return (
        f'                    <li data-title="{html.escape(keywords, quote=True)}">'
        f'<a href="{href}"><strong>{html.escape(label)}</strong><span>{html.escape(context)}</span></a></li>'
    )


def build_index(
    entries: list[tuple[str, str, list[tuple[str, str]]]],
    interactive: set[str],
    topics: dict[str, list[tuple[str, str]]],
) -> str:
    cards = []
    badge = ' <span class="badge">โต้ตอบได้</span>'
    for section_title, section_desc, items in SECTIONS:
        links = []
        for slug, title in items:
            mark = badge if slug in interactive else ""
            sub = topic_list(slug, topics.get(slug, [])) if section_title in TOPIC_SECTIONS else ""
            links.append(f'                    <li><a href="{slug}.html">{html.escape(title)}</a>{mark}{sub}</li>')
        cards.append(
            f"""            <section class="course-section">
                <h2>{html.escape(section_title)}</h2>
                <p>{html.escape(section_desc)}</p>
                <ol>
{chr(10).join(links)}
                </ol>
            </section>"""
        )
    # Chapters come first so they outrank their own sections.
    search_items = [search_item(f"{slug}.html", title, SECTION_OF[slug]) for slug, title, _ in entries]
    for slug, title, headings in entries:
        search_items += [
            search_item(f"{slug}.html#{section_id}", label, title)
            for section_id, label in headings
            if label != title
        ]

    head = page_head(
        f"{SITE_TITLE} | Computer Olympiad Guide",
        DEFAULT_DESCRIPTION,
        canonical=f"{SITE_URL}/index.html",
    )
    return f"""<!DOCTYPE html>
<html lang="th">
<head>
{head}</head>
<body>
{header_html()}

    <main id="main-content" class="container home" tabindex="-1">
        <section class="home-intro">
            <h1>เส้นทางเรียน Competitive Programming สำหรับนักเรียนไทย</h1>
            <p>อ่านตามลำดับค่าย สอวน. หรือค้นหาหัวข้อที่ต้องใช้ทบทวนได้ทันที บทที่มีป้าย <span class="badge">โต้ตอบได้</span> มีแบบฝึกให้ลองเดินอัลกอริทึมทีละขั้นและทายคำตอบ หรือ<a href="{PDF_URL}">อ่านทั้งเล่มเป็น PDF</a></p>
            <label class="search-box">
                <span>ค้นหาหัวข้อ</span>
                <input id="topic-search" type="search" placeholder="เช่น DP, graph, recursion, queue (กด / เพื่อค้นหา)" autocomplete="off">
            </label>
            <ul id="search-results" class="search-results" hidden>
{chr(10).join(search_items)}
                    <li class="search-empty" hidden>ไม่พบหัวข้อที่ค้นหา</li>
            </ul>
        </section>

        <section class="course-grid" aria-label="ลำดับบทเรียน">
{chr(10).join(cards)}
        </section>
    </main>

{footer_html()}

{SEARCH_SCRIPT}
</body>
</html>
"""


def build_404() -> str:
    head = page_head(
        f"ไม่พบหน้า | {SITE_TITLE}",
        "หน้าที่ค้นหาไม่พบ กลับสู่หน้าหลักของคู่มือโอลิมปิกคอมพิวเตอร์",
    )
    return f"""<!DOCTYPE html>
<html lang="th">
<head>
{head}</head>
<body>
{header_html()}

    <main id="main-content" class="container" tabindex="-1">
        <section class="not-found">
            <h1>ไม่พบหน้าที่ค้นหา (404)</h1>
            <p>หน้าที่คุณพยายามเปิดอาจถูกย้ายหรือลบไปแล้ว</p>
            <p><a href="index.html">← กลับสู่หน้าหลัก</a></p>
        </section>
    </main>

{footer_html()}
</body>
</html>
"""


def write_extras() -> None:
    (DOCS / "404.html").write_text(build_404(), encoding="utf-8")
    (DOCS / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n",
        encoding="utf-8",
    )
    pages = ["index.html"]
    pages += [f"{slug}.html" for slug, _ in ORDER if (BOOK / f"{slug}.typ").exists()]
    # No <lastmod>: a build-date stamp made CI's committed-docs check fail on any later day.
    urls = "\n".join(f"  <url><loc>{SITE_URL}/{page}</loc></url>" for page in pages)
    (DOCS / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8",
    )


def main() -> None:
    copy_assets()
    entries: list[tuple[str, str, list[tuple[str, str]]]] = []
    interactive: set[str] = set()
    topics: dict[str, list[tuple[str, str]]] = {}
    for index, (slug, title) in enumerate(ORDER):
        source = BOOK / f"{slug}.typ"
        if not source.exists():
            continue
        fragment = render_content(source)
        fragment, sections, searchable = add_heading_anchors(fragment)
        fragment = insert_lesson_toc(fragment, sections)
        with_math = 'class="math' in fragment
        description = page_description(fragment)
        page_html = wrap_page(slug, title, fragment, page_nav(index), description, with_math)
        (DOCS / f"{slug}.html").write_text(page_html, encoding="utf-8")
        entries.append((slug, title, searchable))
        topics[slug] = sections
        if "data-widget=" in fragment:
            interactive.add(slug)

    (DOCS / "index.html").write_text(build_index(entries, interactive, topics), encoding="utf-8")
    write_extras()
    print(f"Built {len(entries)} lesson pages plus index, 404, robots.txt, sitemap.xml.")


if __name__ == "__main__":
    main()
