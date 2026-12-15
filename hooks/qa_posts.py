"""QA bloqueante de build (2026-12-15): si el frontmatter es YAML invalido
MkDocs lo deja en el markdown y se pinta crudo. En piezas del formato
diario eso, Additional Details o placeholders paran el build: no se
publica roto."""
import re

DIARIO = re.compile(r"^(analisis|noticias)/\d{4}-\d{2}-\d{2}/")


def on_page_markdown(markdown, page, config, **kwargs):
    src = str(getattr(getattr(page, "file", None), "src_path", "") or "")
    if not DIARIO.match(src):
        return markdown
    if re.search(r"^(title|fuente_url|description):", markdown, re.M):
        raise ValueError(f"QA: frontmatter crudo en {src} (YAML invalido?)")
    for basura in ("Additional Details", "@@EEPROT"):
        if basura in markdown:
            raise ValueError(f"QA: basura de plantilla en {src}: {basura}")
    return markdown
