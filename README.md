# limite-fotos

Host de fotos de artículos de Límite Deportes para Power BI, publicado con GitHub Pages.

- Sitio: https://jesusbroca.github.io/limite-fotos/
- Foto de un artículo: `https://jesusbroca.github.io/limite-fotos/fotos/<CODIGO>.jpg`
- Catálogo (se regenera solo en cada push):
  - https://jesusbroca.github.io/limite-fotos/catalogo.xlsx
  - https://jesusbroca.github.io/limite-fotos/catalogo.csv

## Cómo agregar fotos

1. Nombrá cada archivo con el código de Dragonfish, en mayúsculas: `A01735.jpg`.
2. Formato recomendado: JPG 600×600 px, fondo blanco, producto centrado, menos de 60 KB.
3. Subilas a la carpeta `fotos/` (en GitHub: **Add file → Upload files**).
4. Opcional: agregá una fila en `data/articulos.csv` con descripción, marca, SKU de fábrica y color.
5. Al confirmar el commit, GitHub Actions publica las fotos y regenera el catálogo en 1–2 minutos.

## Power BI

**Columna de imagen** en la tabla de artículos:

```DAX
URL_Foto = "https://jesusbroca.github.io/limite-fotos/fotos/" & TRIM(Articulos[ARTCOD]) & ".jpg"
```

Herramientas de columna → Categoría de datos → **URL de imagen**.

**Catálogo como fuente** (Power BI Desktop o Service): Obtener datos → Web →
`https://jesusbroca.github.io/limite-fotos/catalogo.csv` → acceso anónimo.
Es público, así que la actualización programada funciona en Power BI Service sin gateway.

## Estructura

```
fotos/                 fotos de artículos (<CODIGO>.jpg)
data/articulos.csv     metadatos opcionales por código
scripts/build_catalog.py  genera catalogo.csv y catalogo.xlsx
.github/workflows/pages.yml  publica el sitio en cada push a main
```
