"""Genera el catálogo de fotos para Power BI.

Recorre fotos/*.jpg|png|webp, cruza con data/articulos.csv (opcional) y escribe
_site/catalogo.csv y _site/catalogo.xlsx con la URL pública de cada foto.
Lo ejecuta GitHub Actions en cada push a main.
"""
import csv
import os
import subprocess
from datetime import datetime, timezone

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo

# Las fotos se sirven por jsDelivr (CDN) desde la rama "cdn": GitHub Pages limita
# las solicitudes por IP y Excel/Power BI piden muchas imágenes a la vez.
BASE_URL = os.environ.get("BASE_URL", "https://cdn.jsdelivr.net/gh/jesusbroca/limite-fotos@cdn/").rstrip("/") + "/"
FOTOS_DIR = "fotos"
ARTICULOS = "data/articulos.csv"
OUT_DIR = os.environ.get("OUT_DIR", "_site")
EXT = (".jpg", ".jpeg", ".png", ".webp")


def fecha_alta(path):
    """Fecha del primer commit que agregó la foto (AAAA-MM-DD)."""
    try:
        out = subprocess.run(
            ["git", "log", "--diff-filter=A", "--follow", "--format=%cs", "--", path],
            capture_output=True, text=True, check=True,
        ).stdout.split()
        return out[-1] if out else ""
    except Exception:
        return ""


def normalizar(src, dst, size=600, margen=0.92):
    """Recorta márgenes, centra en fondo blanco size x size y guarda JPG liviano."""
    from PIL import Image, ImageChops, ImageOps

    im = ImageOps.exif_transpose(Image.open(src))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        fondo = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(fondo, im)
    im = im.convert("RGB")
    bg = Image.new("RGB", im.size, im.getpixel((0, 0)))
    bbox = ImageChops.difference(im, bg).convert("L").point(lambda p: 255 if p > 15 else 0).getbbox()
    if bbox:
        im = im.crop(bbox)
    k = min(size * margen / im.width, size * margen / im.height)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    lienzo = Image.new("RGB", (size, size), "white")
    lienzo.paste(im, ((size - im.width) // 2, (size - im.height) // 2))
    lienzo.save(dst, "JPEG", quality=85, optimize=True, progressive=True)


def main():
    meta = {}
    if os.path.exists(ARTICULOS):
        with open(ARTICULOS, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                meta[row["Codigo"].strip().upper()] = row

    out_fotos = os.path.join(OUT_DIR, FOTOS_DIR)
    os.makedirs(out_fotos, exist_ok=True)
    rows = []
    for name in sorted(os.listdir(FOTOS_DIR)):
        if not name.lower().endswith(EXT):
            continue
        codigo = os.path.splitext(name)[0].strip().upper()
        m = meta.get(codigo, {})
        path = f"{FOTOS_DIR}/{name}"
        destino = f"{codigo}.jpg"
        try:
            normalizar(path, os.path.join(out_fotos, destino))
        except Exception as e:
            print(f"AVISO: no se pudo procesar {name}: {e}")
            continue
        rows.append({
            "Codigo": codigo,
            "URL_Imagen": f"{BASE_URL}{FOTOS_DIR}/{destino}",
            "Archivo": destino,
            "Descripcion": m.get("Descripcion", ""),
            "Marca": m.get("Marca", ""),
            "SKU_Fabrica": m.get("SKU_Fabrica", ""),
            "Color": m.get("Color", ""),
            "Estado": m.get("Estado", "OK"),
            "Nota": m.get("Nota", ""),
            "Fecha_Alta": fecha_alta(path),
            "Peso_KB": round(os.path.getsize(os.path.join(out_fotos, destino)) / 1024),
        })

    cols = list(rows[0].keys()) if rows else ["Codigo", "URL_Imagen"]
    os.makedirs(OUT_DIR, exist_ok=True)

    with open(os.path.join(OUT_DIR, "catalogo.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    wb = Workbook()
    ws = wb.active
    ws.title = "Catalogo"
    ws.append(cols)
    for r in rows:
        ws.append([r[c] for c in cols])
    for cell in ws[1]:
        cell.font = Font(name="Arial", bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="C00000")
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.font = Font(name="Arial", size=10)
    widths = {"Codigo": 12, "URL_Imagen": 62, "Archivo": 15, "Descripcion": 46, "Marca": 11,
              "SKU_Fabrica": 13, "Color": 20, "Estado": 9, "Nota": 50, "Fecha_Alta": 12, "Peso_KB": 9}
    for i, c in enumerate(cols, start=1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = widths.get(c, 14)
    if rows:
        t = Table(displayName="Catalogo", ref=f"A1:{ws.cell(1, len(cols)).column_letter}{len(rows) + 1}")
        t.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
        ws.add_table(t)
    ws.freeze_panes = "B2"
    info = wb.create_sheet("Info")
    info["A1"] = "Generado automáticamente por GitHub Actions"
    info["A2"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    info["A3"] = f"Fotos: {len(rows)}"
    wb.save(os.path.join(OUT_DIR, "catalogo.xlsx"))
    print(f"Catálogo generado: {len(rows)} fotos")


if __name__ == "__main__":
    main()
