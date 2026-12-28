"""SEO hook Somos El Encuadre (2026-12-28).

Garantiza en cada pagina: canonical, meta description, Open Graph/Twitter,
robots max-image-preview, fechas de articulo, JSON-LD (WebSite/Organization
en home, NewsArticle en piezas fechadas), manifest, RSS y theme-color.
En post-build: limpia el sitemap (fuera locales/404/search/legal/proximamente),
corrige lastmod a la fecha real de la URL y regenera feed.xml con las
piezas mas recientes. Todo con try/except: si algo falla, la web se publica igual.
"""
import html
import json
import re
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import urljoin
from xml.sax.saxutils import escape as xml_escape

LOCALES = ("en/", "fr/", "de/", "pt/")
BASE = "https://elencuadre.pages.dev/"
BRAND = "Somos El Encuadre | Podcast"
DESC = ("Podcast de noticias con guasa. Mala y el vecino enfadado: chiste "
        "primero, dato con fuente y lo que te cuesta el titular.")
LOGO = BASE + "assets/images/logo-nuevo.svg"
SAME_AS = [
    "https://www.youtube.com/@SomosElEncuadre.oficial",
    "https://open.spotify.com/show/18Cg2yjMYpjmqYffJr5gYp",
    "https://go.ivoox.com/sq/3267015",
    "https://t.me/somoselencuadre",
]
# url -> (title, description) para paginas sin frontmatter SEO propio
PAGE_META = {
    "": (BRAND + " — Las noticias, encuadradas con guasa", DESC),
    "glosario/": ("Glosario de técnicas de manipulación | Somos El Encuadre",
                  "58 técnicas de manipulación, sesgos y propaganda con autor, año y definición breve: framing, anclaje, apelación al miedo y más, para detectar el truco del titular."),
    "analisis/": ("Archivo de análisis | Somos El Encuadre",
                  "Todos los análisis de Somos El Encuadre: noticias encuadradas con guasa, dato con fuente, método de manipulación y lo que te cuesta el titular."),
    "noticias/": ("Noticias encuadradas | Somos El Encuadre",
                  "Titulares de la prensa española y europea leídos con lupa: qué dice el medio, qué omite y quién paga la factura."),
    "podcast/": ("Somos El Encuadre | Podcast — noticias con guasa",
                 "Somos El Encuadre en audio: podcast de noticias con guasa en Spotify, iVoox y YouTube. Mala y el vecino enfadado, dato con fuente en cada episodio."),
    "contacto/": ("Contacto | Somos El Encuadre",
                  "Contacta con Somos El Encuadre: correcciones, rectificaciones y propuestas de titulares para encuadrar."),
    "sobre/": ("Método, autoría y correcciones | Somos El Encuadre",
               "Cómo hacemos Somos El Encuadre Podcast, quién firma, cómo usamos IA, cómo citamos fuentes y cómo pedir una corrección."),
    "proximamente/": ("Próximamente | Somos El Encuadre",
                      "Lo que estamos preparando en el laboratorio de Somos El Encuadre."),
}
NOINDEX = {"proximamente/"}


def _esc(s):
    return html.escape(str(s), quote=True)


def on_post_page(output, page, config, **kw):
    try:
        return _post_page(output, page)
    except Exception:
        return output


def _post_page(output, page):
    if "</head>" not in output:
        return output
    url = getattr(page, "url", "") or ""
    meta = getattr(page, "meta", {}) or {}
    canonical = BASE + url
    title = str(meta.get("title") or getattr(page, "title", "") or "").strip()
    desc = str(meta.get("description") or "").strip()
    if url in PAGE_META:
        ptitle, pdesc = PAGE_META[url]
        if not desc:
            desc = pdesc
        # Titulo de pestana propio en paginas clave (evita "Glosario - Somos...")
        output = re.sub(r"<title>.*?</title>",
                        "<title>" + _esc(ptitle) + "</title>", output, count=1, flags=re.S)
        title = ptitle
    if meta.get("title") and url not in PAGE_META:
        # La nav trunca titulos a ~60 caracteres; el <title> usa el completo
        full = str(meta["title"]).strip()
        if "Somos El Encuadre" not in full:
            full += " | Somos El Encuadre"
        output = re.sub(r"<title>.*?</title>",
                        "<title>" + _esc(full) + "</title>", output, count=1, flags=re.S)
    if not desc:
        desc = DESC
    if not title:
        title = BRAND

    add = ""
    if url.startswith(LOCALES) or url in NOINDEX:
        if "noindex" not in output:
            add += '<meta name="robots" content="noindex, nofollow">'
    elif 'name="robots"' not in output and "name=robots" not in output:
        add += '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">'
    if 'rel="canonical"' not in output and "rel=canonical" not in output:
        add += f'<link rel="canonical" href="{_esc(canonical)}">'
    if 'name="description"' not in output and "name=description" not in output:
        add += f'<meta name="description" content="{_esc(desc)}">'
    if "manifest.json" not in output:
        add += '<link rel="manifest" href="/manifest.json">'
    if "theme-color" not in output:
        add += '<meta name="theme-color" content="#050505">'
    if "feed.xml" not in output:
        add += '<link rel="alternate" type="application/rss+xml" title="Somos El Encuadre" href="/feed.xml">'

    # Imagen social: og:image existente > frontmatter > primera imagen > logo nuevo
    img = ""
    m = re.search(r'property=["\']og:image["\']\s+content=["\']([^"\']+)', output)
    if m:
        img = m.group(1)
    if not img and meta.get("image"):
        img = urljoin(BASE, str(meta["image"]))
    if not img:
        m = re.search(r'<img[^>]+src=["\']?([^"\' >]+)', output)
        if m and not m.group(1).startswith("data:"):
            img = urljoin(canonical, m.group(1))
    if not img:
        img = LOGO
    is_article = ("analisis/" in url or "noticias/" in url) and url not in ("analisis/", "noticias/")
    if "og:title" not in output:
        add += (f'<meta property="og:title" content="{_esc(title)}">'
                f'<meta property="og:description" content="{_esc(desc)}">'
                f'<meta property="og:url" content="{_esc(canonical)}">'
                f'<meta property="og:type" content="{"article" if is_article else "website"}">'
                f'<meta property="og:site_name" content="{_esc(BRAND)}">'
                '<meta property="og:locale" content="es_ES">')
    if "og:image" not in output:
        add += f'<meta property="og:image" content="{_esc(img)}">'
    if "twitter:card" not in output:
        add += (f'<meta name="twitter:card" content="summary_large_image">'
                f'<meta name="twitter:title" content="{_esc(title)}">'
                f'<meta name="twitter:description" content="{_esc(desc)}">'
                f'<meta name="twitter:image" content="{_esc(img)}">')

    date = str(meta.get("date") or "")
    if not date:
        m = re.search(r"(\d{4}-\d{2}-\d{2})", url)
        date = m.group(1) if m else ""
    if date and is_article and "article:published_time" not in output:
        add += (f'<meta property="article:published_time" content="{date}T09:00:00+01:00">'
                f'<meta property="article:modified_time" content="{date}T09:00:00+01:00">'
                '<meta property="article:author" content="Somos El Encuadre">')

    if "application/ld+json" not in output:
        ld = None
        if url == "":
            ld = {"@context": "https://schema.org", "@graph": [
                {"@type": "WebSite", "@id": BASE + "#website", "url": BASE,
                 "name": BRAND, "description": DESC, "inLanguage": "es-ES",
                 "publisher": {"@id": BASE + "#org"}},
                {"@type": "Organization", "@id": BASE + "#org", "name": BRAND,
                 "url": BASE, "logo": LOGO, "sameAs": SAME_AS},
                {"@type": "PodcastSeries", "name": BRAND, "url": BASE + "podcast/",
                 "description": DESC, "inLanguage": "es-ES", "sameAs": SAME_AS},
            ]}
        elif is_article and date:
            ld = {"@context": "https://schema.org", "@type": "NewsArticle",
                  "headline": title, "description": desc, "image": [img],
                  "datePublished": date + "T09:00:00+01:00",
                  "dateModified": date + "T09:00:00+01:00",
                  "inLanguage": "es-ES",
                  "author": {"@type": "Organization", "name": "Somos El Encuadre", "url": BASE},
                  "publisher": {"@type": "Organization", "name": BRAND,
                                "logo": {"@type": "ImageObject", "url": LOGO}},
                  "mainEntityOfPage": {"@type": "WebPage", "@id": canonical}}
        if ld:
            add += ('<script type="application/ld+json">'
                    + json.dumps(ld, ensure_ascii=False) + "</script>")
    if add:
        output = output.replace("</head>", add + "</head>", 1)
    return output


def on_post_build(config, **kw):
    try:
        _post_build(config)
    except Exception:
        pass


def _post_build(config):
    site = Path(config["site_dir"])
    sm = site / "sitemap.xml"
    locs = []
    if sm.exists():
        t = sm.read_text(encoding="utf-8", errors="ignore")
        drop = r"(?:en|fr|de|pt|404|search|proximamente|privacidad|aviso-legal)"
        t = re.sub(r"<url>(?:(?!</url>).)*elencuadre\.pages\.dev/" + drop +
                   r"/(?:(?!</url>).)*</url>", "", t, flags=re.S)

        def fix_lastmod(m):
            block = m.group(0)
            lm = re.search(r"<loc>([^<]+)</loc>", block)
            if not lm:
                return block
            d = re.search(r"(\d{4}-\d{2}-\d{2})", lm.group(1))
            if d:
                return re.sub(r"<lastmod>[^<]*</lastmod>",
                              "<lastmod>" + d.group(1) + "</lastmod>", block)
            return re.sub(r"\s*<lastmod>[^<]*</lastmod>", "", block)

        t = re.sub(r"<url>.*?</url>", fix_lastmod, t, flags=re.S)
        sm.write_text(t, encoding="utf-8")
        locs = re.findall(r"<loc>([^<]+)</loc>", t)
    _write_feed(site, locs)


def _write_feed(site, locs):
    items = []
    for loc in locs:
        m = re.search(r"/(?:analisis|noticias)/(\d{4}-\d{2}-\d{2})/", loc)
        if not m or loc.rstrip("/").endswith(("analisis", "noticias")):
            continue
        rel = loc[len(BASE):]
        f = site / rel / "index.html"
        if not f.exists():
            continue
        h = f.read_text(encoding="utf-8", errors="ignore")
        tm = re.search(r"<title>(.*?)</title>", h, flags=re.S)
        desc = ""
        for tag in re.findall(r"<meta[^>]+>", h):
            if "og:description" in tag or 'name="description"' in tag or "name=description" in tag:
                cm = re.search(r'content=(?:"([^"]*)"|\'([^\']*)\'|([^ >]+))', tag)
                if cm:
                    cand = html.unescape(next(g for g in cm.groups() if g)).strip()
                    if cand and cand != DESC:
                        desc = cand
                        break
                    desc = desc or cand
        title = html.unescape(tm.group(1)).strip() if tm else loc
        title = re.sub(r"\s*[-|]\s*Somos El Encuadre\s*$", "", title)
        desc = desc or DESC
        items.append((m.group(1), loc, title, desc))
    items.sort(reverse=True)
    items = items[:30]
    if not items:
        return
    now = format_datetime(datetime.now(timezone.utc))
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>',
           f"<title>{xml_escape(BRAND)}</title><link>{BASE}</link>",
           f"<description>{xml_escape(DESC)}</description><language>es-ES</language>",
           f"<lastBuildDate>{now}</lastBuildDate>",
           f'<atom:link href="{BASE}feed.xml" rel="self" type="application/rss+xml"/>']
    for date, loc, title, desc in items:
        dt = datetime.strptime(date, "%Y-%m-%d").replace(hour=8, tzinfo=timezone.utc)
        out.append("<item>"
                   f"<title>{xml_escape(title)}</title><link>{xml_escape(loc)}</link>"
                   f'<guid isPermaLink="true">{xml_escape(loc)}</guid>'
                   f"<pubDate>{format_datetime(dt)}</pubDate>"
                   f"<description>{xml_escape(desc)}</description></item>")
    out.append("</channel></rss>")
    (site / "feed.xml").write_text("\n".join(out), encoding="utf-8")
