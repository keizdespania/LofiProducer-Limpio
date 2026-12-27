import re
from pathlib import Path
from urllib.parse import urljoin
LOCALES=("en/","fr/","de/","pt/")
BASE="https://elencuadre.pages.dev/"
def on_post_page(output,page,config,**kw):
    url=getattr(page,"url","") or ""
    if url.startswith(LOCALES) and "noindex" not in output:
        output=output.replace("</head>",'<meta name=robots content="noindex, nofollow"></head>',1)
    add=""
    if "manifest.json" not in output: add+='<link rel=manifest href=/manifest.json>'
    if "theme-color" not in output: add+='<meta name=theme-color content="#0a0a0a">'
    if "feed.xml" not in output: add+='<link rel=alternate type=application/rss+xml title="Somos El Encuadre" href=/feed.xml>'
    # og:image siempre: primera imagen del cuerpo o logo (nunca sin imagen social)
    if "og:image" not in output:
        m=re.search(r'<img[^>]+src=["\']?([^"\' >]+)',output)
        img=urljoin(BASE+url,m.group(1)) if m and not m.group(1).startswith("data:") else BASE+"assets/images/logo.jpg"
        add+=f'<meta property="og:image" content="{img}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{img}">'
    # fechas articulo desde meta o ruta analisis/YYYY-MM-DD/
    meta=getattr(page,"meta",{}) or {}
    date=str(meta.get("date") or "")
    if not date:
        m=re.search(r"(\d{4}-\d{2}-\d{2})",url); date=m.group(1) if m else ""
    if date and "article:published_time" not in output and ("analisis/" in url or "noticias/" in url):
        add+=f'<meta property="article:published_time" content="{date}T09:00:00+01:00"><meta property="article:modified_time" content="{date}T09:00:00+01:00"><meta property="article:author" content="Somos El Encuadre">'
    if add and "</head>" in output: output=output.replace("</head>",add+"</head>",1)
    return output
def on_post_build(config,**kw):
    sm=Path(config["site_dir"])/"sitemap.xml"
    if sm.exists():
        t=sm.read_text()
        t=re.sub(r"<url>(?:(?!</url>).)*elencuadre\.pages\.dev/(?:en|fr|de|pt|404|search)/(?:(?!</url>).)*</url>","",t,flags=re.S)
        sm.write_text(t)
