#!/usr/bin/env python3
"""Generate FARULEV publication listing and article pages from catalog.json."""

from __future__ import annotations

import html
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "publications" / "catalog.json"
CSS_VER = "20261227c"
JS_VER = "20261227a"

SITE_LANGS = ("en", "ru", "zh", "ko")
HTML_LANG = {"en": "en", "ru": "ru", "zh": "zh-CN", "ko": "ko"}
OG_LOCALE = {"en": "en_US", "ru": "ru_RU", "zh": "zh_CN", "ko": "ko_KR"}
LISTING_PATH = {
    "en": "/research/",
    "ru": "/ru/research/",
    "zh": "/zh/research/",
    "ko": "/ko/research/",
}
HOME_PATH = {"en": "/", "ru": "/ru/", "zh": "/zh/", "ko": "/ko/"}
SHOP_FILE = {
    "en": ROOT / "shop" / "index.html",
    "ru": ROOT / "ru" / "shop" / "index.html",
    "zh": ROOT / "zh" / "shop" / "index.html",
    "ko": ROOT / "ko" / "shop" / "index.html",
}

UI = {
    "en": {
        "skip": "Skip to content",
        "kicker": "Publications",
        "title": "Articles and preprints",
        "lead": "Open writing by Rodion Farulev on science, music, artificial intelligence and artificial life.",
        "featured": "Featured",
        "all": "All",
        "science": "Science",
        "music": "Music",
        "ai": "AI",
        "artificial-life": "Artificial life",
        "preprint": "Preprint",
        "article": "Article",
        "note": "Note",
        "essay": "Essay",
        "read": "Read the article",
        "pdf": "PDF",
        "code": "Code and results",
        "contents": "Contents",
        "back": "All publications",
        "home_projects": "Software and AI projects",
        "available": "Available in",
        "english": "English",
        "russian": "Russian",
        "by": "Rodion Farulev",
        "projects_note": "Software projects, including Terhon Zen and Antlune, stay on the Research section of the homepage.",
        "listing_title": "Publications | FARULEV",
        "listing_desc": "Articles and open preprints by Rodion Farulev on science, music, AI and artificial life.",
        "nav": "Publications",
        "filter_label": "Filter publications",
        "other_lang_note": "This listing is shown in the site language. Each article opens in the language it was written in.",
    },
    "ru": {
        "skip": "К содержанию",
        "kicker": "Публикации",
        "title": "Статьи и препринты",
        "lead": "Открытые тексты Родиона Фарулева о науке, музыке, искусственном интеллекте и искусственной жизни.",
        "featured": "Главная публикация",
        "all": "Все",
        "science": "Наука",
        "music": "Музыка",
        "ai": "ИИ",
        "artificial-life": "Искусственная жизнь",
        "preprint": "Препринт",
        "article": "Статья",
        "note": "Заметка",
        "essay": "Эссе",
        "read": "Читать статью",
        "pdf": "PDF",
        "code": "Код и результаты",
        "contents": "Содержание",
        "back": "Все публикации",
        "home_projects": "Программы и ИИ-проекты",
        "available": "Доступно на",
        "english": "английском",
        "russian": "русском",
        "by": "Родион Фарулев",
        "projects_note": "Программные проекты, включая Terhon Zen и Antlune, остаются в разделе исследований на главной странице.",
        "listing_title": "Публикации | FARULEV",
        "listing_desc": "Статьи и открытые препринты Родиона Фарулева о науке, музыке, ИИ и искусственной жизни.",
        "nav": "Статьи",
        "filter_label": "Фильтр публикаций",
        "other_lang_note": "Список показан на языке сайта. Статья открывается на языке, на котором она написана.",
    },
    "zh": {
        "skip": "跳到内容",
        "kicker": "发表",
        "title": "文章与预印本",
        "lead": "Rodion Farulev 关于科学、音乐、人工智能与人工生命的公开文章。",
        "featured": "精选",
        "all": "全部",
        "science": "科学",
        "music": "音乐",
        "ai": "人工智能",
        "artificial-life": "人工生命",
        "preprint": "预印本",
        "article": "文章",
        "note": "笔记",
        "essay": "随笔",
        "read": "阅读文章",
        "pdf": "PDF",
        "code": "代码与结果",
        "contents": "目录",
        "back": "全部文章",
        "home_projects": "软件与人工智能项目",
        "available": "提供语言",
        "english": "英语",
        "russian": "俄语",
        "by": "Rodion Farulev",
        "projects_note": "软件项目（包括 Terhon Zen 与 Antlune）仍位于首页的研究栏目。",
        "listing_title": "发表 | FARULEV",
        "listing_desc": "Rodion Farulev 关于科学、音乐、人工智能与人工生命的文章与公开预印本。",
        "nav": "文章",
        "filter_label": "筛选文章",
        "other_lang_note": "本列表使用网站语言。每篇文章以其撰写语言打开。",
    },
    "ko": {
        "skip": "본문으로 건너뛰기",
        "kicker": "출판",
        "title": "논문과 글",
        "lead": "과학, 음악, 인공지능, 인공생명에 관한 Rodion Farulev의 공개 글입니다.",
        "featured": "주요 글",
        "all": "전체",
        "science": "과학",
        "music": "음악",
        "ai": "AI",
        "artificial-life": "인공생명",
        "preprint": "프리프린트",
        "article": "글",
        "note": "노트",
        "essay": "에세이",
        "read": "글 읽기",
        "pdf": "PDF",
        "code": "코드와 결과",
        "contents": "목차",
        "back": "전체 글",
        "home_projects": "소프트웨어와 AI 프로젝트",
        "available": "제공 언어",
        "english": "영어",
        "russian": "러시아어",
        "by": "Rodion Farulev",
        "projects_note": "Terhon Zen과 Antlune을 포함한 소프트웨어 프로젝트는 홈페이지의 연구 섹션에 있습니다.",
        "listing_title": "출판 | FARULEV",
        "listing_desc": "과학, 음악, AI, 인공생명에 관한 Rodion Farulev의 글과 공개 프리프린트.",
        "nav": "글",
        "filter_label": "글 필터",
        "other_lang_note": "목록은 사이트 언어로 표시됩니다. 각 글은 작성된 언어로 열립니다.",
    },
}

LANG_NAME = {
    "en": {"en": "English", "ru": "Russian", "zh": "英语", "ko": "영어"},
    "ru": {"en": "Russian", "ru": "русский", "zh": "俄语", "ko": "러시아어"},
}


def listing_file(lang: str) -> Path:
    if lang == "en":
        return ROOT / "research" / "index.html"
    return ROOT / lang / "research" / "index.html"


def load_catalog() -> dict:
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def extract_between(text: str, start: str, end: str) -> str:
    i = text.find(start)
    j = text.find(end, i)
    if i < 0 or j < 0:
        raise RuntimeError(f"Could not find {start!r} .. {end!r}")
    return text[i : j + len(end)]


def shop_chrome(lang: str) -> tuple[str, str]:
    raw = SHOP_FILE[lang].read_text(encoding="utf-8")
    header = extract_between(raw, '<header class="top solid">', "</header>")
    footer = extract_between(raw, '<footer id="footer">', "</footer>")
    start = raw.find('<div class="mbar">')
    end = raw.find('<div class="pmodal"', start)
    if start < 0 or end < 0:
        raise RuntimeError(f"Could not extract mobile bar from {SHOP_FILE[lang]}")
    mbar = raw[start:end].strip()
    return header, footer + "\n" + mbar


def publications_nav_href(lang: str) -> str:
    return LISTING_PATH[lang]


def research_nav_href(lang: str, on_home: bool) -> str:
    prefix = "" if lang == "en" else f"/{lang}"
    return "#research" if on_home else f"{prefix}/#research"


def patch_header(header: str, lang: str, listing: bool, article_langs: dict | None = None) -> str:
    ui = UI[lang]
    href = publications_nav_href(lang)
    # Shop chrome already includes Publications. Mark it current on listing pages.
    if 'nav-pub' in header or f'href="{href}"' in header:
        header = re.sub(
            rf'<a href="{re.escape(href)}">{re.escape(ui["nav"])}</a>',
            rf'<a class="nav-pub{" on" if listing else ""}"{" aria-current=\"page\"" if listing else ""} href="{href}">{html.escape(ui["nav"])}</a>',
            header,
            count=1,
        )
    else:
        header = re.sub(
            r'(<a href="[^"]*#research">[^<]+</a>)',
            rf'\1<a class="nav-pub{" on" if listing else ""}"{" aria-current=\"page\"" if listing else ""} href="{href}">{html.escape(ui["nav"])}</a>',
            header,
            count=1,
        )
    header = header.replace(' class="nav-shop on" aria-current="page"', ' class="nav-shop"')
    header = header.replace(' class="hshop on" aria-current="page"', ' class="hshop"')
    # Language switcher
    if article_langs:
        targets = {}
        for site_lang in SITE_LANGS:
            if site_lang in article_langs:
                targets[site_lang] = article_langs[site_lang]
            elif "en" in article_langs:
                targets[site_lang] = article_langs["en"]
            else:
                targets[site_lang] = next(iter(article_langs.values()))
        current_article_lang = lang if lang in article_langs else ("en" if "en" in article_langs else next(iter(article_langs)))
    else:
        targets = {site_lang: LISTING_PATH[site_lang] for site_lang in SITE_LANGS}
        current_article_lang = lang

    def repl_lang_block(match: re.Match) -> str:
        block = match.group(0)
        def repl_a(am: re.Match) -> str:
            site_lang = {"en": "en", "ru": "ru", "zh-CN": "zh", "ko": "ko"}[am.group(2)]
            on = site_lang == current_article_lang if article_langs else site_lang == lang
            cls = "lang on" if on else "lang"
            current = ' aria-current="page"' if on else ""
            label = am.group(3)
            hreflang = am.group(2)
            return f'<a class="{cls}"{current} href="{targets[site_lang]}" hreflang="{hreflang}" lang="{hreflang}">{label}</a>'
        return re.sub(
            r'<a class="lang(?: on)?"(?: aria-current="page")? href="[^"]+" hreflang="([^"]+)" lang="([^"]+)">([^<]+)</a>',
            lambda am: repl_a(type("M", (), {"group": lambda self, n: am.group(n if n < 3 else n)})()) or "",
            block,
        )

    # Simpler language replacement
    def replace_lang_anchors(text: str) -> str:
        pattern = re.compile(
            r'<a class="lang(?: on)?"(?: aria-current="page")? href="[^"]+" hreflang="([^"]+)" lang="([^"]+)">([^<]+)</a>'
        )

        def _sub(am: re.Match) -> str:
            hreflang = am.group(1)
            site_lang = {"en": "en", "ru": "ru", "zh-CN": "zh", "ko": "ko"}[hreflang]
            on = (site_lang == current_article_lang) if article_langs else (site_lang == lang)
            cls = "lang on" if on else "lang"
            current = ' aria-current="page"' if on else ""
            return (
                f'<a class="{cls}"{current} href="{targets[site_lang]}" '
                f'hreflang="{hreflang}" lang="{am.group(2)}">{am.group(3)}</a>'
            )

        return pattern.sub(_sub, text)

    header = replace_lang_anchors(header)
    summary = {"en": "EN", "ru": "RU", "zh": "ZH", "ko": "KO"}[current_article_lang if article_langs else lang]
    header = re.sub(r'(<summary aria-label="Language">)[^<]+', rf"\1{summary}", header, count=1)
    return header


def format_date(iso: str, lang: str) -> str:
    dt = datetime.strptime(iso, "%Y-%m-%d")
    if lang == "ru":
        months = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split()
        return f"{dt.day} {months[dt.month - 1]} {dt.year}"
    if lang == "zh":
        return f"{dt.year}年{dt.month}月{dt.day}日"
    if lang == "ko":
        return f"{dt.year}년 {dt.month}월 {dt.day}일"
    return dt.strftime("%d %B %Y").lstrip("0")


def article_lang_for_site(article: dict, site_lang: str) -> str:
    langs = article["langs"]
    if site_lang in langs:
        return site_lang
    default = article.get("defaultLang", "en")
    if default in langs:
        return default
    return next(iter(langs))


def available_label(article: dict, site_lang: str) -> str:
    names = []
    ui = UI[site_lang]
    for code in article["langs"]:
        if code == "en":
            names.append(ui["english"])
        elif code == "ru":
            names.append(ui["russian"])
        else:
            names.append(code)
    return ", ".join(names)


def slugify(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text).strip().lower()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.U)
    text = re.sub(r"[\s_]+", "-", text)
    return text.strip("-") or "section"


def markdown_to_html(src: str) -> str:
    lines = src.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    para: list[str] = []
    list_items: list[str] = []
    list_tag = ""

    def flush_para() -> None:
        nonlocal para
        if para:
            out.append("<p>" + " ".join(para) + "</p>")
            para = []

    def flush_list() -> None:
        nonlocal list_items, list_tag
        if list_items:
            out.append(f"<{list_tag}>" + "".join(f"<li>{item}</li>" for item in list_items) + f"</{list_tag}>")
            list_items = []
            list_tag = ""

    for line in lines:
        if re.match(r"^#{1,3} ", line):
            flush_para()
            flush_list()
            level = len(line) - len(line.lstrip("#"))
            out.append(f"<h{level}>{html.escape(line[level + 1 :].strip())}</h{level}>")
        elif re.match(r"^[-*] ", line):
            flush_para()
            if list_tag != "ul":
                flush_list()
                list_tag = "ul"
            list_items.append(html.escape(line[2:].strip()))
        elif re.match(r"^\d+\. ", line):
            flush_para()
            if list_tag != "ol":
                flush_list()
                list_tag = "ol"
            list_items.append(html.escape(re.sub(r"^\d+\. ", "", line).strip()))
        elif not line.strip():
            flush_para()
            flush_list()
        else:
            flush_list()
            para.append(html.escape(line.strip()))
    flush_para()
    flush_list()
    return "\n".join(out)


def extract_body(source: Path) -> str:
    raw = source.read_text(encoding="utf-8")
    if source.suffix.lower() == ".md":
        return markdown_to_html(raw)
    m = re.search(r"<body[^>]*>(.*)</body>", raw, flags=re.I | re.S)
    if not m:
        return raw
    return m.group(1).strip()


def polish_body(body: str) -> tuple[str, list[tuple[str, str]]]:
    body = re.sub(r"<h1[^>]*>.*?</h1>", "", body, count=1, flags=re.I | re.S)
    toc: list[tuple[str, str]] = []
    used: set[str] = set()

    def add_heading(match: re.Match) -> str:
        tag, attrs, inner = match.group(1), match.group(2), match.group(3)
        hid = None
        idm = re.search(r'\bid="([^"]+)"', attrs)
        if idm:
            hid = idm.group(1)
        else:
            base = slugify(inner)
            hid = base
            n = 2
            while hid in used:
                hid = f"{base}-{n}"
                n += 1
            attrs = f'{attrs} id="{hid}"'
        used.add(hid)
        if tag.lower() == "h2":
            toc.append((hid, re.sub(r"<[^>]+>", "", inner)))
        return f"<{tag}{attrs}>{inner}</{tag}>"

    body = re.sub(r"<(h[23])([^>]*)>(.*?)</\1>", add_heading, body, flags=re.I | re.S)

    def figure(match: re.Match) -> str:
        img = match.group(1)
        altm = re.search(r'alt="([^"]*)"', img)
        cap = html.escape(html.unescape(altm.group(1))) if altm else ""
        cap_html = f"<figcaption>{cap}</figcaption>" if cap else ""
        return f'<figure class="pub-fig">{img}{cap_html}</figure>'

    body = re.sub(r"<p>\s*(<img\b[^>]*>)\s*</p>", figure, body, flags=re.I)

    def autolink(match: re.Match) -> str:
        url = match.group(1)
        trail = ""
        while url and url[-1] in ".,);":
            trail = url[-1] + trail
            url = url[:-1]
        return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>{trail}'

    body = re.sub(r'(?<!href=")(https://[^\s<]+)', autolink, body)
    body = re.sub(r"<table\b", '<div class="pub-table"><table', body, flags=re.I)
    body = re.sub(r"</table>", "</table></div>", body, flags=re.I)
    return body, toc


def page_shell(
    *,
    lang: str,
    title: str,
    description: str,
    canonical: str,
    header: str,
    footer: str,
    main: str,
    extra_head: str = "",
    og_type: str = "website",
    json_ld: str = "",
) -> str:
    html_lang = HTML_LANG[lang]
    if extra_head.strip():
        alts = extra_head
        extra_head_out = ""
        xdefault = canonical
    else:
        alts = "\n".join(
            f'<link rel="alternate" hreflang="{HTML_LANG[code]}" href="https://farulev.com{LISTING_PATH[code]}">'
            for code in SITE_LANGS
        )
        extra_head_out = ""
        xdefault = "https://farulev.com/research/"
    return f"""<!doctype html>
<html lang="{html_lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{html.escape(canonical)}">
{alts}
<link rel="alternate" hreflang="x-default" href="{html.escape(xdefault)}">
<meta name="theme-color" content="#0a0a0a">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="FARULEV">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{html.escape(canonical)}">
<meta property="og:image" content="https://farulev.com/assets/img/og-image.jpg?v=759cbd2135">
<meta property="og:locale" content="{OG_LOCALE[lang]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(description)}">
<link rel="icon" href="/assets/img/favicon.svg?v=508ca19b02" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,200;0,300;0,400;0,500;0,600;0,700;1,300&amp;family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&amp;display=swap&amp;subset=cyrillic" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/style.css?v={CSS_VER}">
{extra_head_out}
{json_ld}
</head>
<body class="pub-body">
<a class="skip" href="#main">{html.escape(UI[lang]["skip"])}</a>
{header}
{main}
{footer}
<script src="/assets/js/main.js?v=20261224a" defer></script>
<script src="/assets/js/publications.js?v={JS_VER}" defer></script>
</body>
</html>
"""


def render_card(article: dict, site_lang: str, featured: bool = False) -> str:
    ui = UI[site_lang]
    alang = article_lang_for_site(article, site_lang)
    meta = article["langs"][alang]
    topic = article["topic"]
    kind = ui.get(article["kind"], article["kind"])
    date = format_date(article["date"], site_lang)
    langs = available_label(article, site_lang)
    cls = "pub-feature" if featured else "pub-card"
    cover = article.get("cover") or ""
    img = (
        f'<img src="{html.escape(cover)}" alt="" width="1200" height="800" loading="lazy">'
        if cover
        else ""
    )
    pdf = meta.get("pdf")
    pdf_html = f'<a href="{html.escape(pdf)}">{html.escape(ui["pdf"])}</a>' if pdf else ""
    code = article.get("code")
    code_html = (
        f'<a href="{html.escape(code)}" target="_blank" rel="noopener">{html.escape(ui["code"])}</a>'
        if code
        else ""
    )
    return f"""<article class="{cls}" data-pub-topic="{html.escape(topic)}">
 <a class="pub-cover" href="{html.escape(meta["path"])}">{img}</a>
 <div class="pub-card-body">
  <p class="pub-meta"><span>{html.escape(kind)}</span><span>{html.escape(ui.get(topic, topic))}</span><time datetime="{html.escape(article["date"])}">{html.escape(date)}</time></p>
  <h2><a href="{html.escape(meta["path"])}">{html.escape(meta["title"])}</a></h2>
  <p class="pub-dek">{html.escape(meta.get("dek") or "")}</p>
  <p class="pub-langs">{html.escape(ui["available"])}: {html.escape(langs)}</p>
  <p class="pub-actions"><a class="btn acc sm" href="{html.escape(meta["path"])}">{html.escape(ui["read"])}</a>{pdf_html}{code_html}</p>
 </div>
</article>"""


def render_listing(catalog: dict, lang: str) -> str:
    ui = UI[lang]
    header, footer = shop_chrome(lang)
    header = patch_header(header, lang, listing=True)
    articles = sorted(catalog["articles"], key=lambda a: a["date"], reverse=True)
    featured = next((a for a in articles if a.get("featured")), articles[0] if articles else None)
    rest = [a for a in articles if a is not featured]
    topics = []
    for a in articles:
        if a["topic"] not in topics:
            topics.append(a["topic"])
    filters = [f'<button type="button" class="pub-filter on" data-pub-filter="all" aria-selected="true">{html.escape(ui["all"])}</button>']
    for topic in topics:
        filters.append(
            f'<button type="button" class="pub-filter" data-pub-filter="{html.escape(topic)}" aria-selected="false">{html.escape(ui.get(topic, topic))}</button>'
        )
    featured_html = render_card(featured, lang, featured=True) if featured else ""
    cards = "\n".join(render_card(a, lang) for a in rest)
    extra = f'<div class="pub-list">{cards}</div>' if cards else ""
    home = HOME_PATH[lang]
    research = f"{home}#research" if home != "/" else "/#research"
    main = f"""<main id="main">
<section class="shop-hero pub-hero"><div class="wrap">
 <a class="shop-back" href="{research}">{html.escape(ui["home_projects"])}</a>
 <p class="kicker">{html.escape(ui["kicker"])}</p>
 <h1>{html.escape(ui["title"])}</h1>
 <p class="lead">{html.escape(ui["lead"])}</p>
 <p class="pub-note">{html.escape(ui["projects_note"])}</p>
</div></section>
<section class="pub-index"><div class="wrap">
 <div class="pub-filters" role="tablist" aria-label="{html.escape(ui["filter_label"])}">{"".join(filters)}</div>
 {featured_html}
 {extra}
</div></section>
</main>"""
    return page_shell(
        lang=lang,
        title=ui["listing_title"],
        description=ui["listing_desc"],
        canonical=f"https://farulev.com{LISTING_PATH[lang]}",
        header=header,
        footer=footer,
        main=main,
        json_ld='<script type="application/ld+json">{"@context":"https://schema.org","@type":"CollectionPage","name":"FARULEV Publications","url":"https://farulev.com'
        + LISTING_PATH[lang]
        + '"}</script>',
    )


def render_article(article: dict, article_lang: str) -> str:
    meta = article["langs"][article_lang]
    site_lang = article_lang if article_lang in SITE_LANGS else "en"
    ui = UI[site_lang]
    header, footer = shop_chrome(site_lang)
    paths = {code: data["path"] for code, data in article["langs"].items()}
    header = patch_header(header, site_lang, listing=True, article_langs=paths)
    source = ROOT / meta["source"]
    body, toc = polish_body(extract_body(source))
    toc_html = ""
    if toc:
        items = "".join(f'<li><a href="#{html.escape(hid)}">{html.escape(label)}</a></li>' for hid, label in toc)
        toc_html = f'<nav class="pub-toc" aria-label="{html.escape(ui["contents"])}"><p>{html.escape(ui["contents"])}</p><ul>{items}</ul></nav>'
    pdf = meta.get("pdf")
    pdf_html = f'<a class="btn sm" href="{html.escape(pdf)}">{html.escape(ui["pdf"])}</a>' if pdf else ""
    code = article.get("code")
    code_html = (
        f'<a class="btn sm" href="{html.escape(code)}" target="_blank" rel="noopener">{html.escape(ui["code"])}</a>'
        if code
        else ""
    )
    lang_switch = []
    for code, data in article["langs"].items():
        label = UI[site_lang]["english"] if code == "en" else UI[site_lang]["russian"] if code == "ru" else code
        on = " on" if code == article_lang else ""
        lang_switch.append(f'<a class="pub-lang{on}" href="{html.escape(data["path"])}">{html.escape(label)}</a>')
    listing = LISTING_PATH[site_lang]
    date = format_date(article["date"], site_lang)
    kind = ui.get(article["kind"], article["kind"])
    topic = ui.get(article["topic"], article["topic"])
    main = f"""<main id="main">
<article class="pub-article">
 <header class="shop-hero pub-hero"><div class="wrap pub-article-head">
  <a class="shop-back" href="{listing}">{html.escape(ui["back"])}</a>
  <p class="pub-meta"><span>{html.escape(kind)}</span><span>{html.escape(topic)}</span><time datetime="{html.escape(article["date"])}">{html.escape(date)}</time></p>
  <h1>{html.escape(meta["title"])}</h1>
  <p class="pub-by">{html.escape(ui["by"])}</p>
  <div class="pub-toolbar">
   <div class="pub-lang-switch">{"".join(lang_switch)}</div>
   <div class="pub-actions">{pdf_html}{code_html}</div>
  </div>
 </div></header>
 <div class="wrap pub-read">
  {toc_html}
  <div class="pub-prose">
{body}
  </div>
 </div>
</article>
</main>"""
    json_ld = {
        "@context": "https://schema.org",
        "@type": "ScholarlyArticle",
        "headline": meta["title"],
        "datePublished": article["date"],
        "inLanguage": HTML_LANG.get(article_lang, article_lang),
        "author": {"@type": "Person", "name": "Rodion Farulev", "url": "https://farulev.com/"},
        "url": "https://farulev.com" + meta["path"],
        "isAccessibleForFree": True,
    }
    extra = "\n".join(
        f'<link rel="alternate" hreflang="{code}" href="https://farulev.com{data["path"]}">'
        for code, data in article["langs"].items()
    )
    return page_shell(
        lang=site_lang,
        title=f'{meta["title"]} | FARULEV',
        description=meta.get("dek") or meta["title"],
        canonical="https://farulev.com" + meta["path"],
        header=header,
        footer=footer,
        main=main,
        extra_head=extra,
        og_type="article",
        json_ld=f'<script type="application/ld+json">{json.dumps(json_ld, ensure_ascii=False)}</script>',
    )


def update_sitemap(catalog: dict) -> None:
    path = ROOT / "sitemap.xml"
    text = path.read_text(encoding="utf-8")
    # Remove previously generated publication urls if rebuilding.
    text = re.sub(r"\n <!-- publications -->.*?<!-- /publications -->", "", text, flags=re.S)
    urls = []
    listing_alts = "".join(
        f'<xhtml:link rel="alternate" hreflang="{HTML_LANG[code]}" href="https://farulev.com{LISTING_PATH[code]}"/>'
        for code in SITE_LANGS
    )
    listing_alts += '<xhtml:link rel="alternate" hreflang="x-default" href="https://farulev.com/research/"/>'
    for lang in SITE_LANGS:
        urls.append(f' <url><loc>https://farulev.com{LISTING_PATH[lang]}</loc>{listing_alts}</url>')
    for article in catalog["articles"]:
        alts = "".join(
            f'<xhtml:link rel="alternate" hreflang="{code}" href="https://farulev.com{data["path"]}"/>'
            for code, data in article["langs"].items()
        )
        for data in article["langs"].values():
            urls.append(f' <url><loc>https://farulev.com{data["path"]}</loc>{alts}</url>')
    block = "\n <!-- publications -->\n" + "\n".join(urls) + "\n <!-- /publications -->\n"
    text = text.replace("</urlset>", block + "</urlset>")
    path.write_text(text, encoding="utf-8")


def assert_no_long_dashes(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    if "\u2014" in text or "\u2013" in text:
        raise RuntimeError(f"Long dash found in {path}")


def main() -> None:
    catalog = load_catalog()
    for lang in SITE_LANGS:
        out = listing_file(lang)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_listing(catalog, lang), encoding="utf-8")
        assert_no_long_dashes(out)
    for article in catalog["articles"]:
        for article_lang, meta in article["langs"].items():
            rel = meta["path"].lstrip("/")
            out = ROOT / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(render_article(article, article_lang), encoding="utf-8")
            # Scientific source may contain hyphens; generated chrome must not add long dashes.
            chrome_only = out.read_text(encoding="utf-8")
            # Check UI chrome by scanning generated wrapper around the prose.
            if "\u2014" in chrome_only.split('<div class="pub-prose">')[0] or "\u2013" in chrome_only.split('<div class="pub-prose">')[0]:
                raise RuntimeError(f"Long dash in article chrome: {out}")
    update_sitemap(catalog)
    print("Built publications pages.")


if __name__ == "__main__":
    main()
