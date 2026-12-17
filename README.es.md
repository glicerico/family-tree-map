# Family Tree Map

**Convierte tu árbol genealógico en un mapa animado de la historia de tu familia.**

Cada punto es un ancestro vivo en ese año. Cada línea une el lugar donde nació un padre con el de su hijo. Al darle *play*, ves a tu familia cruzar océanos, fundar pueblos y mudarse de región, siglo tras siglo. Puedes arrastrar el mapa, acercarte y tocar a cualquier persona para conocerla.

![Atlas de una familia ficticia: líneas que cruzan el Atlántico de España a México en 1610](docs/captura.png)

**[Ver la demo en vivo con una familia ficticia →](https://glicerico.github.io/family-tree-map/)** ([in English](https://glicerico.github.io/family-tree-map/en.html)). También está en `docs/` al descargar el repositorio.

**[Haz el mapa de tu familia en tu navegador →](https://glicerico.github.io/family-tree-map/make/)** Sin instalar nada, y tu archivo no sale de tu computadora.

Además del mapa, tu atlas trae:

- **Tu historia, siglo por siglo:** cuántos nacieron, dónde y qué fronteras cruzaron.
- **Las cuatro ramas de tus abuelos**, cada una con su geografía, su profundidad y sus inmigrantes.
- **Las rutas que trajeron a tu familia:** España → México, Italia → Argentina, Irlanda → Estados Unidos, o las que tenga tu árbol.
- **Hallazgos automáticos:**
  - el ancestro del que desciendes por más caminos;
  - el más antiguo;
  - el que nació más lejos;
  - la llegada más reciente;
  - las parejas que eran parientes entre sí.
- **Un abanico de 10 generaciones** que muestra qué lugares de tu árbol siguen vacíos.
- **De dónde viene cada generación** y cómo queda tu árbol «en papel».
- **Pistas para investigar:**
  - ancestros sin padres;
  - fechas imposibles;
  - lugares mal ubicados;
  - personas sin ninguna fuente.
- **Castas y calidades coloniales**, con su significado, si tu árbol las registra.

Todo queda en **un solo archivo HTML** que funciona sin internet y puedes guardar o enviar a tu familia. El botón **Guardar video** graba la animación en MP4 para mandarla por WhatsApp o redes.

---

## La forma más fácil: en tu navegador

1. Exporta tu árbol como archivo GEDCOM. La [guía paso a paso](https://glicerico.github.io/family-tree-map/guide/?lang=es) cubre FamilySearch, Ancestry, MyHeritage, Findmypast, Geni y los programas de escritorio.
2. Abre **[Haz tu mapa](https://glicerico.github.io/family-tree-map/make/)** y suelta ahí el archivo.
3. Revisa quién va al centro, deja que ubique tus pueblos en el mapa si tu archivo no trae coordenadas, y pulsa **Crear mi mapa**.

La página corre este mismo programa dentro de tu navegador ([Pyodide](https://pyodide.org)): tu archivo no se sube a ningún lado. Lo único que sale de tu computadora, y solo si lo autorizas, es el texto de cada lugar, que se envía a OpenStreetMap para encontrar sus coordenadas.

---

## Con un agente de IA

Si usas un asistente de programación (Claude Code, Codex, Cursor, Gemini CLI, Copilot u otro), no necesitas leer más.

1. Descarga este repositorio: botón **Code → Download ZIP**, o `git clone https://github.com/glicerico/family-tree-map`.
2. Abre la carpeta con tu agente.
3. Dile:

> **Lee AGENTS.md y ayúdame a crear el atlas de mi familia.**

El agente revisa que tengas Python, te muestra la demo y te pregunta de dónde vienen tus datos. Luego te guía para descargarlos, revisa el archivo, ubica los lugares y genera tu página. En [AGENTS.md](AGENTS.md) están las instrucciones que sigue, incluidas las reglas de privacidad.

**Tu contraseña nunca pasa por el agente.** Si tus datos están en FamilySearch, el agente te pide que corras la descarga en tu propia terminal y que escribas ahí tu usuario y tu contraseña. El script se niega a correr si no está en una terminal tuya.

---

## Si prefieres hacerlo tú

Solo necesitas **Python 3.8 o más nuevo**. Construir el atlas no requiere instalar nada más.

```bash
# 1. Prueba con la familia ficticia
python3 atlas.py demo -o mis_datos/demo.html

# 2. Consigue tu GEDCOM (ver abajo) y guárdalo como mis_datos/arbol.ged

# 3. Revisa el archivo: quién es la raíz, cuántos ancestros, qué falta
python3 atlas.py revisar mis_datos/arbol.ged

# 4. Si tu archivo no trae coordenadas (Ancestry, MyHeritage…), ubica los lugares
python3 atlas.py ubicar mis_datos/arbol.ged

# 5. Genera tu atlas y ábrelo en el navegador
python3 atlas.py construir mis_datos/arbol.ged -o mis_datos/atlas.html
```

En Windows usa `py` en lugar de `python3`. La carpeta `mis_datos/` está excluida de git, para que tus datos no terminen en un repositorio por accidente.

### ¿De dónde saco mi GEDCOM?

GEDCOM es el formato estándar para intercambiar árboles genealógicos. Casi todos los servicios lo exportan. En [guides/obtener-tus-datos.md](guides/obtener-tus-datos.md) están los pasos detallados de cada uno.

| Dónde está tu árbol | Cómo obtenerlo |
|---|---|
| **FamilySearch** | `python3 descargar/familysearch.py` en tu terminal. Usa [getmyancestors](https://github.com/Linekio/getmyancestors), un programa libre y no oficial; descarga 10 generaciones o más e incluye coordenadas. |
| **Ancestry** | Árboles → tu árbol → Configuración del árbol → Exportar árbol |
| **MyHeritage** | Árbol genealógico → Administrar árboles → Exportar a GEDCOM |
| **Gramps, RootsMagic, Family Tree Maker, Heredis…** | Archivo → Exportar → GEDCOM |

### Ver más generaciones (FamilySearch)

```bash
python3 descargar/familysearch.py --ampliar 6
```

Busca a los ancestros que se quedaron sin padres, baja 6 generaciones más sobre cada uno y las une con tu árbol. Puedes repetirlo hasta que el árbol de FamilySearch ya no tenga más.

---

## Opciones

| Opción de `construir` | Para qué sirve |
|---|---|
| `--raiz ID` | Elige la persona central: `@I12@`, un ID de FamilySearch (`fs:KWZQ-123`) o parte de su nombre. Para buscarla: `python3 atlas.py personas ARCHIVO --buscar Nombre`. |
| `--familia "García López"` | Apellidos del encabezado |
| `--titulo`, `--subtitulo` | Textos propios en lugar de los automáticos |
| `--idioma en` | Idioma de la página, `es` o `en`. Por defecto, el de tu sistema. |
| `--destacados archivo.txt` | Personas con nota propia, con la cadena que te une a ellas y su eslabón más débil. Ver [ejemplos/destacados_ficticios.txt](ejemplos/destacados_ficticios.txt). |
| `--regiones archivo.json` | Agrupa estados o países en regiones históricas propias. Ver [ejemplos/regiones_ejemplo.json](ejemplos/regiones_ejemplo.json). |
| `--max-regiones N` | Cuántas regiones tienen color propio, de 2 a 7 |
| `--lugares archivo.csv` | Coordenadas propias. Por defecto se usa `lugares.csv` junto al GEDCOM. |
| `--vivos mostrar` | Incluye nombres y fechas de personas vivas (ver Privacidad) |

Otros comandos:

- `revisar`: diagnóstico en JSON.
- `personas`: busca IDs.
- `frontera`: IDs de FamilySearch de los ancestros sin padres.
- `lugares`: anota en `lugares.csv` los lugares sin coordenadas, para llenarlos a mano.
- `ubicar`: busca esos lugares en OpenStreetMap.

Los mensajes siguen el idioma de tu sistema, español o inglés; para elegirlo, usa `FTM_LANG=es` o `FTM_LANG=en`. Para ver todas las opciones: `python3 atlas.py --help`.

## Privacidad

- **Todo corre en tu computadora**, en la terminal o en la versión del navegador, que descarga el programa pero nunca sube tu archivo. Construir el atlas no se conecta a internet. Las únicas conexiones son dos pasos que tú eliges:
  - la descarga de FamilySearch;
  - `ubicar`, que manda a OpenStreetMap **solo el texto de los lugares**, como «Cerralvo, Nuevo León, México». Nunca manda nombres de personas ni fechas. Siempre pregunta antes.
- **Las personas vivas se ocultan por defecto.** Se considera viva a quien no tiene registro de muerte y nació hace menos de 100 años. En la página aparece como «tu madre» o «tu abuelo», sin nombre, con la década en lugar del año y el estado en lugar del pueblo.
- **Tu contraseña de FamilySearch** solo la escribes tú, en tu terminal, cuando getmyancestors la pide. No se guarda en ningún archivo.
- **El HTML que generas sí contiene los nombres de tus ancestros.** Compártelo con quien tú quieras. Si lo publicas en internet, recuerda que los árboles en línea pueden tener errores sobre personas reales.

## Cómo funciona

1. **Lee el GEDCOM.**
   - Acepta las versiones 5.5 y 5.5.1, en UTF-8, ANSEL o Windows-1252.
   - Entiende fechas en español, inglés, francés y portugués, y las aproximadas.
2. **Calcula tus ancestros directos.**
   - Para cada uno obtiene la generación y cuántos caminos llevan a él. En comunidades pequeñas una misma persona aparece muchas veces: es el «colapso de pedigrí».
   - Calcula la cadena más corta que te une con cada ancestro.
3. **Ubica cada lugar.**
   - Usa las coordenadas del archivo solo si coinciden con el texto. Si una coordenada de «Monterrey, Nuevo Reino de León» cae en España, la descarta.
   - Reconoce nombres históricos como Nueva España, Nueva Galicia, Reino de Castilla o British Colonial America.
   - Corrige errores frecuentes de los árboles colaborativos.
4. **Agrupa por regiones.**
   - Divide tu país en estados o provincias, y cada país extranjero cuenta como una región.
   - Las 7 regiones con más ancestros reciben un color revisado para ser distinguible con daltonismo.
5. **Genera un solo HTML** con los datos, el mapa base, D3 y el código de la página.

```
atlas/           el programa (Python, sin dependencias)
  plantilla/     la página: index.html, estilo.css, app.js
  recursos/      mapa base, nombres de lugares, alias históricos, sucesos, castas
  vendor/        D3 y topojson-client
descargar/       descarga desde FamilySearch
ejemplos/        familia ficticia y archivos de ejemplo
guides/          cómo obtener tus datos (en español e inglés)
herramientas/    regenerar la demo, el mapa base y el paquete del navegador
pruebas/         pruebas automáticas
docs/            el sitio publicado: demos, make/ (la versión en el navegador) y guide/
```

## Contribuir

Tu ayuda sirve sobre todo en tres frentes:

- **Alias históricos** de tu región, en [atlas/recursos/alias_historicos.csv](atlas/recursos/alias_historicos.csv).
- **Sucesos** de tu país, en [atlas/recursos/eventos.json](atlas/recursos/eventos.json).
- **Fechas de fundación** de ciudades, en [atlas/recursos/fundaciones.csv](atlas/recursos/fundaciones.csv).

Antes de proponer un cambio, corre `python3 -m unittest discover pruebas`. Si cambiaste algo en `atlas/`, corre también `python3 herramientas/construir_web.py` para que la versión del navegador use el mismo código. Nunca incluyas árboles de personas reales en el repositorio: para probar, usa la familia ficticia (`herramientas/generar_demo.py`).

## Créditos y licencia

Código bajo licencia [MIT](LICENSE). Mapa base de [Natural Earth](https://www.naturalearthdata.com/) (dominio público). Gráficas con [D3](https://d3js.org/) y [topojson-client](https://github.com/topojson/topojson-client) (ISC). La descarga de FamilySearch usa [getmyancestors](https://github.com/Linekio/getmyancestors) (GPL), que se instala aparte y no se incluye aquí. La búsqueda de lugares usa [OpenStreetMap Nominatim](https://nominatim.org/) (datos © colaboradores de OpenStreetMap, ODbL). Más detalles en [CREDITS.md](CREDITS.md).

*English version: [README.md](README.md).*
