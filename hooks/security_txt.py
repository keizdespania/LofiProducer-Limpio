"""Escribe /.well-known/security.txt en el build (MkDocs ignora dotfiles)."""
import os

CONTENT = """Contact: mailto:somoselencuadre@gmail.com
Expires: 2027-12-28T00:00:00.000Z
Preferred-Languages: es
Canonical: https://elencuadre.pages.dev/.well-known/security.txt
"""


def on_post_build(config):
    out = os.path.join(config["site_dir"], ".well-known")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "security.txt"), "w", encoding="utf-8") as f:
        f.write(CONTENT)


import re

_GENERATOR = re.compile(r'<meta name="?generator"?[^>]*>\s*')


def on_post_page(html, page, config):
    """Quita el meta generator (versiones MkDocs/Material) de cada página."""
    return _GENERATOR.sub("", html)
