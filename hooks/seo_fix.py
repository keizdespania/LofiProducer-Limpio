import re
from pathlib import Path
LOCALES=("en/","fr/","de/","pt/")
def on_post_page(output,page,config,**kw):
    url=getattr(page,"url","") or ""
    if url.startswith(LOCALES) and "noindex" not in output:
        output=output.replace("</head>",chr(60)+"meta name=robots content=\"noindex, nofollow\">"+"</head>",1)
    if "manifest.json" not in output:
        output=output.replace("</head>",chr(60)+"link rel=manifest href=/manifest.json>"+"</head>",1)
    if "theme-color" not in output:
        output=output.replace("</head>",chr(60)+"meta name=theme-color content=\"#0a0a0a\">"+"</head>",1)
    return output
def on_post_build(config,**kw):
    sm=Path(config["site_dir"])/"sitemap.xml"
    if sm.exists():
        t=sm.read_text()
        t=re.sub(r"<url>(?:(?!</url>).)*elencuadre\.pages\.dev/(?:en|fr|de|pt)/(?:(?!</url>).)*</url>","",t,flags=re.S)
        sm.write_text(t)
