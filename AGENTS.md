# AGENTS.md — instrucciones para agentes de IA

Tu tarea: ayudar a una persona a crear **el atlas de su familia**, una página HTML con un mapa animado, a partir de su árbol genealógico. Lo más probable es que la persona no programe. Háblale en su idioma, con frases cortas y sin jerga. Haz tú todos los pasos que puedas y pídele solo lo que solo ella puede hacer.

## Reglas que no se rompen

1. **Nunca pidas, leas, escribas ni guardes contraseñas.**
   - La descarga de FamilySearch la corre la persona en **su propia terminal**. Ahí escribe su usuario y su contraseña cuando getmyancestors los pide.
   - `descargar/familysearch.py` se niega a correr sin una terminal interactiva. No intentes sortearlo:
     - nada de `-p` ni `--password`;
     - nada de `--save-settings`;
     - no le pases la contraseña por tubería, variable de entorno ni `expect`.
   - Si la persona te escribe su contraseña en el chat, dile que no hacía falta y que conviene cambiarla.
2. **Los datos de la persona son privados.**
   - El GEDCOM, el atlas generado y `lugares.csv` van en `mis_datos/`, que git ignora.
   - Nunca los agregues a un commit ni los subas a un issue, gist, pastebin u otro servicio.
   - Nunca copies nombres de ancestros a archivos fuera de `mis_datos/`.
3. **Las personas vivas se ocultan** (es el valor por defecto). Usa `--vivos mostrar` solo si la persona lo pide explícitamente y después de explicarle que la página incluirá nombres y fechas de gente viva.
4. **`ubicar` se conecta a internet.** Envía a OpenStreetMap Nominatim el texto de cada lugar; no envía nombres de personas ni fechas.
   - **Pide permiso antes** y explica qué se envía. Solo con el permiso de la persona agrega `--si`.
   - No lo corras en paralelo ni lo modifiques para ir más rápido: las normas de Nominatim piden una consulta por segundo como máximo.
5. **No publiques la página** (GitHub Pages, Netlify, un gist u otro sitio) si la persona no lo pide. Si lo pide, recuérdale que la página contiene los nombres de sus ancestros.

## Paso a paso

### 0. Preparar

- Comprueba Python: `python3 --version` (en Windows, `py --version`). Se necesita 3.8 o más nuevo.
- Construir el atlas no requiere instalar nada: no hay dependencias.
- Si falta Python, ayúdale a instalarlo desde python.org o con el gestor de paquetes de su sistema.
- Trabaja siempre desde la raíz de este repositorio.

### 1. Enseñar la demo

```bash
python3 atlas.py demo -o mis_datos/demo.html
```

Ábrela por la persona: `open` en macOS, `xdg-open` en Linux, `start` en Windows. Si no puedes abrirla, dale la ruta. Explícale en dos frases qué verá: un mapa que se anima siglo a siglo, que puede arrastrar y acercar, y debajo los capítulos, ramas, rutas y hallazgos. La familia de la demo es ficticia.

### 2. Preguntar de dónde vienen sus datos

Pregúntale dónde tiene su árbol:

- **Ya tiene un archivo `.ged`:** pídele la ruta y cópialo a `mis_datos/arbol.ged`.
- **FamilySearch:** sigue el paso 3.
- **Ancestry, MyHeritage, Findmypast, Geni u otro programa** (Gramps, RootsMagic, Family Tree Maker, Heredis, MacFamilyTree…): dale los pasos de [guias/datos.md](guias/datos.md) para exportar un GEDCOM. Cuando lo tenga, cópialo a `mis_datos/arbol.ged`.

### 3. Descargar de FamilySearch (lo hace la persona)

Explícale, sin alarmar:

- Se usa **getmyancestors**, un programa libre y no oficial. Se conecta con su cuenta como si fuera ella en el navegador.
- Se instala en un entorno aparte (`.venv-descarga/`), con la versión fija 1.2.0.
- Su contraseña la escribe ella y no se guarda.
- FamilySearch tuvo una descarga oficial de hasta 8 generaciones, pero ya no está disponible.

Pídele que **abra una terminal en la carpeta del repositorio** y escriba:

```bash
python3 descargar/familysearch.py
```

En Windows: `py descargar\familysearch.py`. El script pregunta cuántas generaciones bajar; 10 es un buen comienzo. Según el tamaño del árbol tarda de 5 a 40 minutos.

- **Claude Code:** el prefijo `!` no sirve para este paso, porque no da una terminal interactiva para la contraseña. Tiene que ser una terminal aparte.
- **Al terminar:** pídele que te avise («listo») y comprueba que exista `mis_datos/arbol.ged`.
- **Si falla:** lee `mis_datos/descarga.log` y busca el error. Puede ser una contraseña equivocada, la conexión o un límite de FamilySearch.

### 4. Revisar el archivo

```bash
python3 atlas.py revisar mis_datos/arbol.ged
```

Devuelve un JSON. Si `ok` es `false` o hay `avisos` graves, resuélvelos antes de seguir:

- **Confirma la raíz.** El atlas se construye desde `raiz.nombre`: pregúntale si es ella (o la persona que quiere poner al centro).
  - Si no lo es: `python3 atlas.py personas mis_datos/arbol.ged --buscar "Nombre"` y luego usa `--raiz @I123@` o `--raiz fs:XXXX-XXX` en todos los comandos.
- **`raiz_sin_padres`:** la raíz elegida casi seguro está mal. Busca la correcta como en el punto anterior.
- **`lugares_vagos` o `pocos_lugares`:** su archivo no trae coordenadas (pasa con Ancestry, MyHeritage y casi todos los programas). Sin coordenadas el mapa solo muestra círculos por estado, sin las líneas de migración. Ofrécele el paso 5.
- **`pocos_ancestros`:** el atlas lucirá vacío. Sugiérele bajar más generaciones (paso 9).

### 5. Ubicar los lugares (solo si hace falta y con permiso)

Pide permiso y luego corre:

```bash
python3 atlas.py ubicar mis_datos/arbol.ged --si
```

- **Qué se envía:** solo el texto de cada lugar, por ejemplo «Cerralvo, Nuevo León, México», a OpenStreetMap.
- **Cuánto tarda:** como un segundo por lugar distinto (500 lugares, unos 10 minutos). Avísale antes.
- **Dónde queda:** en `mis_datos/lugares.csv`, que `construir` usa automáticamente.
- **Si se interrumpe:** vuelve a correrlo. Retoma donde quedó.
- **Lo que no encuentra:** queda con `fuente=sin-resultado`. Si son pocos y frecuentes, puedes buscar tú sus coordenadas y llenar `lat` y `lon` en el CSV. No adivines: si no estás seguro, déjalo vacío.

### 6. Construir

```bash
python3 atlas.py construir mis_datos/arbol.ged -o mis_datos/atlas.html
```

Agrega `--raiz …` si cambió la raíz. Opciones útiles: pregúntale el apellido de la familia o deduce los dos apellidos de la raíz si es obvio.

- `--familia "Apellido Apellido"`
- `--idioma en`
- `--titulo "…"`

Tarda segundos. Abre la página.

### 7. Contarle lo que encontró

Usa el JSON de `revisar` para darle 3 o 4 datos concretos que le den ganas de explorar. Por ejemplo:

- cuántos ancestros y generaciones tiene;
- el año más antiguo;
- de qué países vienen;
- quién es el ancestro con más caminos.

Dile cómo usar la página:

- **Mapa:** arrastrar para moverlo; Ctrl + rueda o pellizcar para acercar; los botones + y −.
- **Vistas:** los botones de vistas; «Seguir la historia con la cámara».
- **Personas:** tocar un punto para ver su ficha; el buscador arriba a la derecha.
- **Recorridos:** «Ver este siglo en el mapa» en cada capítulo.

Si puedes tomar capturas de pantalla, revisa que la página se vea bien.

### 8. Personalizar (si quiere)

- **Personas destacadas:** un conquistador, un fundador, alguien de quien se habla en la familia. Crea `mis_datos/destacados.txt` con el formato de [ejemplos/destacados_ficticios.txt](ejemplos/destacados_ficticios.txt), una por línea: `ID o nombre | nota`. Luego usa `--destacados mis_datos/destacados.txt`. La página muestra la cadena que lo une con esa persona y el eslabón con menos fuentes.
- **Regiones históricas:** por ejemplo, juntar los estados del noreste. Crea un JSON como [ejemplos/regiones_ejemplo.json](ejemplos/regiones_ejemplo.json) y usa `--regiones`. Los códigos de estado son ISO 3166-2 (`MX-NLE`, `ES-SE`, `US-TX`).
- **Corregir un lugar:** edita `mis_datos/lugares.csv`. La columna `lugar` debe ser idéntica al texto del GEDCOM.

### 9. Más generaciones (FamilySearch)

Pídele que corra en su terminal:

```bash
python3 descargar/familysearch.py --ampliar 6
```

Baja 6 generaciones más sobre cada ancestro sin padres y lo une al árbol; la versión anterior se guarda en `mis_datos/arbol_anterior.ged`. Después repite los pasos 4 a 6. Se puede repetir mientras FamilySearch tenga más.

### 10. Compartir

- La página es un solo archivo HTML que funciona sin internet. La persona puede enviarlo por correo, WhatsApp o una memoria USB.
- Las personas vivas aparecen sin nombre: como «tu madre», con la década y no el año exacto.
- Si quiere publicarla en internet, ayúdale solo si lo pide (regla 5).

## Referencia de comandos

| Comando | Qué hace |
|---|---|
| `python3 atlas.py demo [-o archivo]` | Página de ejemplo con la familia ficticia |
| `python3 atlas.py revisar ARCHIVO [--raiz R]` | Diagnóstico JSON: raíz, ancestros, generaciones, lugares, avisos, siguiente paso. Sale con código 1 si hay un problema grave. |
| `python3 atlas.py personas ARCHIVO --buscar TEXTO` | Lista personas con su ID del GEDCOM y de FamilySearch |
| `python3 atlas.py construir ARCHIVO [opciones]` | Genera la página. Ver `--help`. |
| `python3 atlas.py ubicar ARCHIVO --si` | Busca coordenadas en OpenStreetMap; solo con permiso |
| `python3 atlas.py lugares ARCHIVO` | Anota en `lugares.csv` los lugares sin coordenadas, para llenarlos a mano |
| `python3 atlas.py frontera ARCHIVO` | IDs de FamilySearch de los ancestros sin padres |
| `python3 descargar/familysearch.py [N] [--ampliar N]` | Descarga de FamilySearch; solo la persona, en su terminal |

Todos los comandos aceptan nombres en inglés: `build`, `check`, `people`, `places`, `geocode`, `frontier`.

## Problemas frecuentes

| Síntoma | Qué hacer |
|---|---|
| `La raíz … es ambigua` | Usa `personas --buscar` y pasa el ID exacto con `--raiz` |
| El mapa casi no tiene líneas | Faltan coordenadas: paso 5 |
| Un pueblo aparece en otro país | Corrige su fila en `mis_datos/lugares.csv`, o agrégala con lat y lon correctas |
| `UnicodeDecodeError` o nombres con caracteres raros | El lector detecta UTF-8, UTF-16, ANSEL y Windows-1252; si aun así falla, pide a la persona que exporte de nuevo eligiendo UTF-8 |
| La descarga de FamilySearch se corta | Volver a correrla; revisar `mis_datos/descarga.log` |
| La página pesa mucho (más de 15 MB) | Es normal con más de 10,000 ancestros; funciona igual |

## Si vas a modificar el código

- **Estructura:**
  - `atlas/` es Python sin dependencias: `gedcom.py` lee el GEDCOM, `geo.py` ubica los lugares, `modelo.py` calcula todo, `pagina.py` arma el HTML.
  - La página está en `atlas/plantilla/`: `index.html`, `estilo.css` y `app.js` (D3, canvas).
  - Los textos fijos del HTML van como `[[español|English]]`; los de `app.js` usan `tr('es','en')`.
- **Pruebas:** `python3 -m unittest discover pruebas`.
- **Datos de prueba:**
  - Usa solo la familia ficticia (`herramientas/generar_demo.py` la regenera).
  - Nunca subas árboles de personas reales.
- **Demo publicada:** `python3 atlas.py demo -o docs/index.html`.
