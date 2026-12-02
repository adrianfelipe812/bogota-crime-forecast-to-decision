"""Genera un PDF por informe (docs/informes/*.md, guia_lenguaje_natural, model_card, README.en) en docs/pdf/.

Markdown -> HTML (mistune, con tablas) -> PDF con Edge o Chrome sin interfaz.
No instala nada. Si no hay navegador, deja el HTML en docs/pdf/ y avisa.

    $env:PYTHONPATH="src;."; python scripts/11_informes_pdf.py
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import mistune

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "docs" / "pdf"
FUENTES = sorted((RAIZ / "docs" / "informes").glob("*.md")) + [RAIZ / "docs" / "guia_lenguaje_natural.md", RAIZ / "docs" / "model_card.md", RAIZ / "README.en.md"]
NAVEGADORES = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
               r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
               r"C:\Program Files\Google\Chrome\Application\chrome.exe"]

CSS = """
@page { size: A4; margin: 18mm 16mm; }
body { font-family: "Segoe UI", system-ui, sans-serif; font-size: 10.5pt; line-height: 1.5; color: #191919; }
h1 { font-size: 20pt; border-bottom: 2px solid #257de0; padding-bottom: 6px; margin-top: 0; }
h2 { font-size: 14pt; margin-top: 22px; color: #0e3d7e; }
h3 { font-size: 11.5pt; margin-top: 16px; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 9.5pt; page-break-inside: avoid; }
th, td { border: 1px solid #d0d0d0; padding: 4px 7px; text-align: left; vertical-align: top; }
th { background: #eef4fc; }
img { max-width: 100%; display: block; margin: 10px auto; page-break-inside: avoid; }
blockquote { border-left: 3px solid #257de0; margin: 10px 0; padding: 2px 12px; background: #f5f9fe; color: #333; }
code { font-family: Consolas, monospace; font-size: 9pt; background: #f3f3f3; padding: 1px 3px; border-radius: 3px; }
pre { background: #f3f3f3; padding: 8px; overflow-x: auto; font-size: 8.5pt; page-break-inside: avoid; }
pre code { background: none; padding: 0; }
a { color: #1757ac; text-decoration: none; }
"""


def navegador():
    for n in NAVEGADORES:
        if Path(n).exists():
            return n
    return shutil.which("msedge") or shutil.which("chrome")


def a_html(md_path: Path) -> str:
    texto = md_path.read_text(encoding="utf-8")
    cuerpo = mistune.create_markdown(plugins=["table", "strikethrough"])(texto)
    # enlaces entre .md -> .pdf hermanos (los enlaces a carpetas/figuras no se tocan)
    cuerpo = re.sub(r'href="([^"#]*?)([A-Za-z0-9_]+)\.md"', r'href="\2.pdf"', cuerpo)
    return f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{md_path.stem}</title><style>{CSS}</style></head><body>{cuerpo}</body></html>'


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    nav = navegador()
    if not nav:
        print("No encontre Edge ni Chrome: genero solo el HTML.")
    perfil = SALIDA / "_perfil_tmp"
    fallos = 0
    for md in FUENTES:
        tmp = md.with_name(f"_{md.stem}.tmp.html")        # junto al .md: las rutas relativas de las figuras siguen valiendo
        tmp.write_text(a_html(md), encoding="utf-8")
        pdf = SALIDA / f"{md.stem}.pdf"
        if not nav:
            shutil.copy(tmp, SALIDA / f"{md.stem}.html")
            tmp.unlink()
            continue
        pdf.unlink(missing_ok=True)
        cmd = [nav, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={perfil}",
               f"--print-to-pdf={pdf}", tmp.resolve().as_uri()]
        try:
            subprocess.run(cmd, check=False, timeout=120, capture_output=True)
        except subprocess.TimeoutExpired:
            pass
        tmp.unlink(missing_ok=True)
        ok = pdf.exists() and pdf.stat().st_size > 2000
        fallos += 0 if ok else 1
        print(f"{'ok ' if ok else 'FALLO'} {pdf.name}" + (f" ({pdf.stat().st_size/1024:.0f} KB)" if ok else ""))
    shutil.rmtree(perfil, ignore_errors=True)
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
