# Family Tree Map

**Turn your family tree into an animated map of your family's history.**

Each dot is an ancestor alive in that year. Each line joins a parent's birthplace to their child's. Press *play* and watch your family cross oceans, found towns and move between regions, century after century. Drag the map, zoom in and tap anyone to meet them.

![Atlas of a fictional family: lines crossing the Atlantic from Spain to Mexico in 1625](docs/captura.png)

**[See the live demo with a fictional family →](https://glicerico.github.io/family-tree-map/en.html)** ([en español](https://glicerico.github.io/family-tree-map/)). It is also in `docs/` once you download the repository.

**[Make your own map in your browser →](https://glicerico.github.io/family-tree-map/make/)** Nothing to install, and your file never leaves your computer.

Besides the map, your atlas includes:

- **Your family's story, century by century:** how many were born, where, and which borders they crossed.
- **Your four grandparents' branches**, each with its own geography, depth and immigrants.
- **The routes that brought your family together:** Spain → Mexico, Italy → Argentina, Ireland → United States, or whichever your tree holds.
- **Automatic findings:**
  - the ancestor you descend from by the most paths ("pedigree collapse");
  - your earliest ancestor;
  - the furthest birthplace;
  - the most recent arrival;
  - couples who were related to each other.
- **A 10-generation fan chart** that shows which slots of your tree are still empty.
- **Where each generation came from**, and your tree's "on paper" mix.
- **Research clues:**
  - ancestors with no parents;
  - impossible dates;
  - misplaced coordinates;
  - people with no sources.
- **Colonial *casta* labels explained**, if your records have them.

Everything ends up in **one self-contained HTML file** that works offline, and that you can keep or send to your family. A **Save video** button records the animation as an MP4 to share on WhatsApp or social media. The page can be generated in English or Spanish.

---

## The easiest way: in your browser

1. Export your tree as a GEDCOM file. The [step-by-step guide](https://glicerico.github.io/family-tree-map/guide/?lang=en) covers FamilySearch, Ancestry, MyHeritage, Findmypast, Geni and desktop programs.
2. Open **[Make your map](https://glicerico.github.io/family-tree-map/make/)** and drop the file on it.
3. Check who goes at the centre, let it place your towns on the map if your file has no coordinates, and click **Make my map**.

The page runs this same program inside your browser ([Pyodide](https://pyodide.org)): your file is never uploaded anywhere. The only thing that leaves your computer, and only if you allow it, is the text of each place, sent to OpenStreetMap to find its coordinates.

---

## With an AI agent

If you use a coding agent (Claude Code, Codex, Cursor, Gemini CLI, Copilot or another), you don't need to read further.

1. Download this repository: **Code → Download ZIP**, or `git clone https://github.com/glicerico/family-tree-map`.
2. Open the folder with your agent.
3. Tell it:

> **Read AGENTS.md and help me create my family atlas.**

The agent checks you have Python, shows you the demo and asks where your tree lives. Then it guides you through getting the data, checks the file, places your towns on the map and builds your page. [AGENTS.md](AGENTS.md) holds the instructions it follows, privacy rules included. The agent talks to you in your own language.

**Your password never goes through the agent.** If your tree is on FamilySearch, the agent asks you to run the download in your own terminal and type your username and password there. The script refuses to run anywhere else.

---

## Doing it yourself

You only need **Python 3.8 or newer**. Building the atlas installs nothing else.

```bash
# 1. Try the fictional family
python3 atlas.py demo --idioma en -o mis_datos/demo.html

# 2. Get your GEDCOM file (see below) and save it as mis_datos/arbol.ged

# 3. Check the file: who the root person is, how many ancestors, what is missing
python3 atlas.py check mis_datos/arbol.ged

# 4. If your file has no coordinates (Ancestry, MyHeritage…), place your towns
python3 atlas.py geocode mis_datos/arbol.ged

# 5. Build your atlas and open it in your browser
python3 atlas.py build mis_datos/arbol.ged --idioma en -o mis_datos/atlas.html
```

On Windows, use `py` instead of `python3`. The `mis_datos/` folder ("my data") is excluded from git, so your data never ends up in a repository by accident.

### Where do I get my GEDCOM?

GEDCOM is the standard format for exchanging family trees, and almost every service exports it. Step-by-step instructions for each service are in [guides/getting-your-data.md](guides/getting-your-data.md).

| Where your tree lives | How to get it |
|---|---|
| **FamilySearch** | Run `python3 descargar/familysearch.py` in your own terminal. It uses [getmyancestors](https://github.com/Linekio/getmyancestors), a free, unofficial program; it downloads 10 or more generations, coordinates included. |
| **Ancestry** | Trees → your tree → Tree Settings → Export tree |
| **MyHeritage** | Family tree → Manage trees → Export to GEDCOM |
| **Gramps, RootsMagic, Family Tree Maker, Heredis…** | File → Export → GEDCOM |

### More generations (FamilySearch)

```bash
python3 descargar/familysearch.py --ampliar 6
```

It finds the ancestors whose parents are missing, downloads 6 more generations above each one and merges them into your tree. Repeat it until FamilySearch has nothing more.

---

## Options

| `build` option | What it does |
|---|---|
| `--raiz ID` | The central person: `@I12@`, a FamilySearch ID (`fs:KWZQ-123`) or part of their name. To find it: `python3 atlas.py people FILE --buscar Name`. |
| `--familia "Smith Jones"` | Family name(s) for the header |
| `--titulo`, `--subtitulo` | Your own title and subtitle instead of the automatic ones |
| `--idioma en` | Page language, `en` or `es`. By default, your system's language. |
| `--destacados file.txt` | People to feature, each with your note, the chain that links you to them and its weakest link. See [ejemplos/destacados_ficticios.txt](ejemplos/destacados_ficticios.txt). |
| `--regiones file.json` | Group states or countries into your own historical regions. See [ejemplos/regiones_ejemplo.json](ejemplos/regiones_ejemplo.json). |
| `--max-regiones N` | How many regions get their own colour, 2 to 7 |
| `--lugares file.csv` | Your own coordinates. By default, `lugares.csv` next to the GEDCOM is used. |
| `--vivos mostrar` | Include names and dates of living people (see Privacy) |

Other commands:

- `check`: JSON diagnosis.
- `people`: look up IDs.
- `frontier`: FamilySearch IDs of the ancestors with no parents.
- `places`: lists the places without coordinates in `lugares.csv`, so you can fill them in by hand.
- `geocode`: looks those places up on OpenStreetMap.

Every command also has a Spanish name (`construir`, `revisar`, `personas`, `frontera`, `lugares`, `ubicar`). Messages follow your system's language, English or Spanish; set `FTM_LANG=es` or `FTM_LANG=en` to choose. For the full list of options: `python3 atlas.py --help`.

## Privacy

- **Everything runs on your computer**, in the terminal or in the browser version, which downloads the program but never uploads your file. Building the atlas never connects to the internet. The only connections are two steps you choose:
  - the FamilySearch download;
  - `geocode`, which sends OpenStreetMap **only the text of each place**, like "Cerralvo, Nuevo León, México". It never sends names or dates, and it always asks first.
- **Living people are hidden by default.** Anyone with no death record who was born less than 100 years ago counts as living. On the page they appear as "your mother" or "your grandfather", with no name, the decade instead of the year, and the state instead of the town.
- **Your FamilySearch password** is typed only by you, in your terminal, when getmyancestors asks for it. It is never saved to a file.
- **The HTML you build does contain your ancestors' names.** Share it with whoever you like. If you publish it online, remember that online trees can contain errors about real people.

## How it works

1. **Reads the GEDCOM.**
   - Accepts versions 5.5 and 5.5.1, in UTF-8, UTF-16, ANSEL or Windows-1252.
   - Understands dates in Spanish, English, French and Portuguese, approximate ones included.
2. **Works out your direct ancestors.**
   - For each one it finds the generation and how many paths lead to them. In small communities the same person appears many times: that is "pedigree collapse".
   - It also finds the shortest chain linking you to each ancestor.
3. **Places every town.**
   - It uses the file's coordinates only if they match the place text. If a coordinate for "Monterrey, Nuevo Reino de León" lands in Spain, it is dropped.
   - It recognises historical names like New Spain, Nueva Galicia, Kingdom of Castile or British Colonial America.
   - It corrects common errors in collaborative trees.
4. **Groups them into regions.**
   - Your home country is split into states or provinces; each foreign country counts as one region.
   - The 7 regions with the most ancestors get colours chosen to stay distinguishable with colour blindness.
5. **Writes a single HTML file** with the data, the base map, D3 and the page's code.

```
atlas/           the program (Python, no dependencies)
  plantilla/     the page: index.html, estilo.css, app.js
  recursos/      base map, place names, historical aliases, events, castas
  vendor/        D3 and topojson-client
descargar/       FamilySearch download
ejemplos/        fictional family and example files
guides/          how to get your data
herramientas/    regenerate the demo, the base map and the browser bundle
pruebas/         automated tests
docs/            the published site: demos, make/ (the browser version) and guide/
```

The code and its comments are in Spanish; the documentation is in English and Spanish.

## Contributing

The most useful contributions:

- **Historical place names** from your region, in [atlas/recursos/alias_historicos.csv](atlas/recursos/alias_historicos.csv).
- **Historical events** for your country, in [atlas/recursos/eventos.json](atlas/recursos/eventos.json).
- **Town founding dates**, in [atlas/recursos/fundaciones.csv](atlas/recursos/fundaciones.csv).

Before you open a pull request, run `python3 -m unittest discover pruebas`. If you changed anything in `atlas/`, also run `python3 herramientas/construir_web.py` so the browser version gets the same code. Never add trees of real people to the repository: to test, use the fictional family (`herramientas/generar_demo.py`).

## Credits and licence

Code under the [MIT](LICENSE) licence.

- Base map: [Natural Earth](https://www.naturalearthdata.com/) (public domain).
- Charts: [D3](https://d3js.org/) and [topojson-client](https://github.com/topojson/topojson-client) (ISC).
- FamilySearch download: [getmyancestors](https://github.com/Linekio/getmyancestors) (GPL). It is installed separately and not included here.
- Place lookup: [OpenStreetMap Nominatim](https://nominatim.org/) (data © OpenStreetMap contributors, ODbL).

More details in [CREDITS.md](CREDITS.md).

*Versión en español: [README.es.md](README.es.md).*
