"""Versiona CSS/JS propios con hash de contenido.

Cloudflare sirve /stylesheets/* y /javascripts/* con max-age=86400.
Sin ?v=<hash>, un movil puede seguir usando el CSS de ayer aunque el
deploy sea nuevo (paso 2026-12-16 con los colores del indice).
"""
import hashlib
import re
from pathlib import Path

ASSETS = (
    "stylesheets/extra.css",
    "javascripts/analisis.js",
    "javascripts/consent-elencuadre.js",
    "javascripts/ga4-elencuadre.js",
)
_versions = {}

def _version(config, asset):
    if asset not in _versions:
        path = Path(config["docs_dir"]) / asset
        _versions[asset] = hashlib.sha256(path.read_bytes()).hexdigest()[:10] if path.exists() else "0"
    return _versions[asset]

def on_post_page(output, page, config, **kwargs):
    for asset in ASSETS:
        version = _version(config, asset)
        pattern = re.compile(
            r"((?:href|src)\s*=\s*[\"']?)((?:\.\./|/)?)" + re.escape(asset) + r"(?:\?v=[A-Za-z0-9]+)?",
            re.IGNORECASE,
        )
        output = pattern.sub(lambda m, a=asset, v=version: m.group(1) + m.group(2) + a + "?v=" + v, output)
    return output
