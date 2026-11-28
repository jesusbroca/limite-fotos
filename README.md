# limite-fotos

Host de fotos de artículos de Límite Deportes para Power BI, publicado con GitHub Pages.

- Sitio: https://jesusbroca.github.io/limite-fotos/
- Foto de un artículo (CDN jsDelivr, usar esta en Excel y Power BI):
  `https://cdn.jsdelivr.net/gh/jesusbroca/limite-fotos@cdn/fotos/<CODIGO>.jpg`
  (GitHub Pages limita las solicitudes por IP; jsDelivr no.)
- Catálogo (se regenera solo en cada push):
  - https://jesusbroca.github.io/limite-fotos/catalogo.xlsx
  - https://jesusbroca.github.io/limite-fotos/catalogo.csv

## Cómo agregar fotos

1. Nombrá cada archivo con el código de Dragonfish: `A01735.jpg` (mayúsculas o minúsculas da igual).
2. Cualquier tamaño y formato (JPG, PNG, WEBP). La publicación la recorta, la centra en fondo blanco
   y la convierte a JPG 600×600 liviano. La URL siempre queda `fotos/<CODIGO>.jpg`.
   Ideal: foto lateral del producto sobre fondo blanco, menos de 5 MB.
3. Subilas a la carpeta `fotos/` (en GitHub: entrar a `fotos` → **Add file → Upload files**).
   Para reemplazar una foto, subí otra con el mismo nombre.
4. Opcional: agregá una fila en `data/articulos.csv` con descripción, marca, SKU de fábrica y color.
5. Al confirmar el commit, GitHub Actions publica las fotos y regenera el catálogo en 1–2 minutos.
   Las fotos nuevas aparecen al instante en jsDelivr; las reemplazadas se purgan automáticamente
   (puede tardar unos minutos en verse la versión nueva).

## Power BI

**Columna de imagen** en la tabla de artículos:

```DAX
URL_Foto = "https://cdn.jsdelivr.net/gh/jesusbroca/limite-fotos@cdn/fotos/" & TRIM(Articulos[ARTCOD]) & ".jpg"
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
