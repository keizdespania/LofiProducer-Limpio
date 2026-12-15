"""on_pre_build: fusiona web/media -> web/docs/media sin borrar ficheros solo-en-docs.

Antes hacia rmtree(docs/media) y copiaba web/media: las imagenes que el
ilustrador deja en docs/media/imagenes (edicion del dia) se borraban en cada
build y los posts salian sin imagen (2026-12-15). Ahora merge: web/media
manda en conflictos, docs-only se conserva.
"""
import shutil
from pathlib import Path

def on_pre_build(config, **kwargs):
    src = Path(__file__).resolve().parent.parent / "media"
    dst = Path(__file__).resolve().parent.parent / "docs" / "media"
    if not src.is_dir():
        return
    dst.mkdir(parents=True, exist_ok=True)
    for p in src.rglob("*"):
        if p.is_file():
            d = dst / p.relative_to(src)
            d.parent.mkdir(parents=True, exist_ok=True)
            if not d.exists() or d.stat().st_size != p.stat().st_size:
                shutil.copy2(p, d)
    print(f"[copy_media] merge OK, {sum(1 for _ in dst.rglob('*') if _.is_file())} ficheros en web/docs/media/")
