# Cómo obtener tu árbol en formato GEDCOM

*In English: [getting-your-data.md](getting-your-data.md).*

**¿Prefieres verlo?** Los mismos pasos, en formato visual: [glicerico.github.io/family-tree-map/guide](https://glicerico.github.io/family-tree-map/guide/?lang=es). Con el archivo en mano también puedes saltarte la terminal y [hacer tu mapa en el navegador](https://glicerico.github.io/family-tree-map/make/).

GEDCOM (`.ged`) es el formato estándar para intercambiar árboles genealógicos. Guárdalo como `mis_datos/arbol.ged` dentro de esta carpeta; `mis_datos/` nunca se sube a git.

Después corre `python3 atlas.py revisar mis_datos/arbol.ged`. Si dice que faltan coordenadas, pasa a [Lugares sin coordenadas](#lugares-sin-coordenadas).

## FamilySearch

FamilySearch tenía una descarga oficial, limitada a 8 generaciones, pero su página indica que ya no está disponible. Hay dos caminos:

### 1. getmyancestors (recomendado)

[getmyancestors](https://github.com/Linekio/getmyancestors) es un programa libre (GPL) y no oficial que entra a FamilySearch con tu cuenta y descarga tus ancestros.

- Trae 10 generaciones o más.
- Incluye coordenadas, fuentes y notas.
- Con `--ampliar` sigue subiendo por las ramas.

En Ubuntu, Debian o Mint, primero instala `python3-venv` (`sudo apt install python3-venv`). Luego, en una terminal abierta en la carpeta del repositorio:

```bash
python3 descargar/familysearch.py          # Windows: py descargar\familysearch.py
```

El script hace esto:

1. Crea un entorno aparte e instala getmyancestors 1.2.0.
2. Te pregunta cuántas generaciones quieres.
3. Deja que getmyancestors te pida tu usuario y tu contraseña directamente; no se guardan.

La descarga avanza con calma, unas 3 peticiones por segundo. Con 10 generaciones tarda de 5 a 40 minutos.

Para seguir subiendo después:

```bash
python3 descargar/familysearch.py --ampliar 6
```

Para empezar desde otra persona (un abuelo, por ejemplo): `python3 descargar/familysearch.py 10 --persona XXXX-XXX`. El ID está en la dirección de su perfil de FamilySearch.

### 2. Programas certificados por FamilySearch

**RootsMagic**, **Ancestral Quest** y otros programas de la [galería de soluciones de FamilySearch](https://www.familysearch.org/en/innovate/solutions-gallery/) se conectan con el inicio de sesión oficial. Pueden importar tu árbol y luego exportarlo a GEDCOM. Este camino suele traer los lugares sin coordenadas: usa después `ubicar`.

## Ancestry

1. Entra en **Árboles** (Trees) y elige tu árbol.
2. En el menú del árbol, abre **Configuración del árbol** (Tree Settings).
3. A la derecha, en *Administrar tu árbol* (Manage your tree), pulsa **Exportar árbol** (Export tree) y confirma.
4. Cuando termine de prepararse, pulsa **Descargar tu archivo GEDCOM**.

Solo el dueño del árbol puede exportarlo. El archivo no trae coordenadas: usa `ubicar`.

## MyHeritage

1. En la pestaña **Árbol genealógico**, abre **Administrar árboles**.
2. Junto al nombre del árbol, pulsa **Exportar a GEDCOM**.
3. Recibirás el archivo por correo o como descarga.

No trae coordenadas: usa `ubicar`.

## Findmypast

En la lista de tus árboles, usa el ícono de **exportar** y descarga el GEDCOM cuando esté listo.

## Geni, WikiTree y otros sitios

Busca la opción **Exportar GEDCOM** o **Descargar GEDCOM** en la página de tu árbol o de tu perfil. En algunos sitios la exportación es parcial o requiere una cuenta de pago.

## Programas de escritorio

| Programa | Menú |
|---|---|
| Gramps | Árbol genealógico → Exportar… → GEDCOM |
| RootsMagic | Archivo → Exportar → GEDCOM |
| Family Tree Maker | Archivo → Exportar → GEDCOM 5.5 |
| Heredis | Archivo → Exportar → GEDCOM |
| MacFamilyTree | Exportar → GEDCOM |
| Legacy | Archivo → Exportar → GEDCOM |

Si el programa ofrece elegir la codificación, elige **UTF-8**. El atlas también lee ANSEL, Windows-1252 y UTF-16.

## Lugares sin coordenadas

El mapa necesita la latitud y la longitud de cada lugar para dibujar las líneas entre generaciones.

- **FamilySearch:** las incluye.
- **Casi todos los demás:** guardan solo el texto, como «Cerralvo, Nuevo León, México».

Sin coordenadas, el atlas igual funciona, pero cada ancestro se dibuja como un círculo en el centro de su estado o país, y no hay líneas.

Para ubicarlos:

```bash
python3 atlas.py ubicar mis_datos/arbol.ged
```

**Qué hace:**

- Busca cada lugar distinto en [OpenStreetMap](https://www.openstreetmap.org/), a una consulta por segundo.
- Envía solo el texto del lugar: ningún nombre de persona ni fecha.
- Entiende nombres históricos: «Monterrey, Nuevo Reino de León, Nueva España» se busca como «Monterrey, Nuevo León, México».
- Si un nombre se repite en varios lugares, prefiere el más cercano a los demás lugares de esa región.

**Qué hace con los resultados:**

- Los guarda en `mis_datos/lugares.csv`, que el atlas usa solo.
- Si se interrumpe, al volver a correrlo retoma donde quedó.
- Los lugares que no encuentra quedan marcados como `sin-resultado`. Puedes llenar su `lat` y `lon` a mano, copiándolas de cualquier mapa.

**Para llenar todo a mano** sin conectarte: `python3 atlas.py lugares mis_datos/arbol.ged` anota en `lugares.csv` los lugares pendientes.
