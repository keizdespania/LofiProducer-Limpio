"""on_post_page: og:image/twitter:image siempre (2026-12-15).

Imagen desde frontmatter `image:` o convencion del ilustrador
(post_{fecha}_{sufijo}.png / noticia_{fecha}_{nnn}.png). Sin imagen del
dia, no inventa: deja la pagina como estaba.
"""
import re
from pathlib import Path

BASE = "https://elencuadre.pages.dev"
SUFIJO = {"index": "largo_1", "dossier": "dossier_1",
          "angulo": "mediano_1", "pildora": "pildora_1"}


def _imagen(page):
    meta = getattr(page, "meta", {}) or {}
    img = meta.get("image") or ""
    if img:
        return img if img.startswith("http") else BASE + "/" + img.lstrip("/")
    src = str(getattr(getattr(page, "file", None), "src_path", "") or "")
    m = re.match(r"analisis/(\d{4}-\d{2}-\d{2})/(\w+)\.md$", src)
    if m and m.group(2) in SUFIJO:
        return f"{BASE}/media/imagenes/post_{m.group(1)}_{SUFIJO[m.group(2)]}.png"
    m = re.match(r"noticias/(\d{4}-\d{2}-\d{2})/(\d{3})-.*\.md$", src)
    if m:
        return f"{BASE}/media/imagenes/noticia_{m.group(1)}_{m.group(2)}.png"
    return ""


def on_post_page(output, page, config, **kwargs):
    if "og:image" in output:
        return output
    img = _imagen(page)
    if not img or "</head>" not in output:
        return output
    tags = (f'<meta property="og:image" content="{img}">'
            f'<meta name="twitter:card" content="summary_large_image">'
            f'<meta name="twitter:image" content="{img}">')
    return output.replace("</head>", tags + "</head>", 1)
