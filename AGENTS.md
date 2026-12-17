# AGENTS.md — instructions for AI agents

Your job: help a person build **their family atlas**, a single HTML page with an animated map, from their family tree. They most likely don't program.

- **Talk to them in their own language** (this repo serves many Spanish speakers).
- Use short sentences and no jargon.
- Do every step you can yourself. Ask them only for what only they can do.

Every command has a Spanish and an English name. Messages follow the system language (English or Spanish); set `FTM_LANG=en` or `FTM_LANG=es` to choose. Translate for the person if they speak another language.

**No terminal needed:** if the person would rather not install anything, or you can't run commands for them, point them to the browser version, https://glicerico.github.io/family-tree-map/make/ . It runs this same program in their browser, the file never leaves their computer, and it offers to geocode places with their consent. The export guide is at https://glicerico.github.io/family-tree-map/guide/ .

## Rules you never break

1. **Never ask for, read, write or store passwords.**
   - The person runs the FamilySearch download **in their own terminal** and types their username and password there, when getmyancestors asks.
   - `descargar/familysearch.py` refuses to run without an interactive terminal. Don't try to get around it:
     - no `-p` or `--password`;
     - no `--save-settings`;
     - no piping, environment variables or `expect`.
   - If they paste their password into the chat anyway, tell them it wasn't needed and that they should change it.
2. **Their data is private.**
   - The GEDCOM, the generated atlas and `lugares.csv` live in `mis_datos/`, which git ignores.
   - Never commit them, and never upload them to an issue, gist, pastebin or any other service.
   - Never copy ancestors' names into files outside `mis_datos/`.
3. **Living people stay hidden**, which is the default. Use `--vivos mostrar` only if the person explicitly asks for it, after you explain that the page will then include names and dates of living people.
4. **`geocode` goes online.** It sends each place's text to OpenStreetMap Nominatim; it never sends people's names or dates.
   - **Ask permission first** and say what is sent. Add `--si` only once they agree.
   - Don't run it in parallel or change it to go faster: Nominatim's policy allows at most one request per second.
5. **Don't publish the page** (GitHub Pages, Netlify, a gist or any other site) unless the person asks. If they ask, remind them that the page contains their ancestors' names.

## Step by step

### 0. Set up

- Check Python: `python3 --version` (on Windows, `py --version`). Version 3.8 or newer is needed.
- Building the atlas installs nothing: there are no dependencies.
- If Python is missing, help them install it from python.org or their system's package manager.
- On Ubuntu, Debian or Mint the FamilySearch download also needs `sudo apt install python3-venv` (the person runs it: it asks for their system password).
- Always work from the root of this repository.

### 1. Show the demo

```bash
python3 atlas.py demo -o mis_datos/demo.html            # --idioma es|en; default: the system language
```

Open it for them: `open` on macOS, `xdg-open` on Linux, `start` on Windows. If you can't, give them the path. Explain in two sentences what they will see: a map that animates century by century, which they can drag and zoom, and below it chapters, branches, routes and findings. The demo family is fictional.

Ask which language they want their page in and pass `--idioma es` or `--idioma en`; the default is the system language.

### 2. Ask where their tree lives

- **They already have a `.ged` file:** ask for the path and copy it to `mis_datos/arbol.ged`.
- **FamilySearch:** go to step 3.
- **Ancestry, MyHeritage, Findmypast, Geni or a desktop program** (Gramps, RootsMagic, Family Tree Maker, Heredis, MacFamilyTree…): give them the steps in [guides/getting-your-data.md](guides/getting-your-data.md) to export a GEDCOM. When they have it, copy it to `mis_datos/arbol.ged`.

### 3. FamilySearch download (the person does this)

Explain, without alarming them:

- It uses **getmyancestors**, a free, unofficial program that logs in with their account the way they would in the browser.
- It is installed in a separate environment (`.venv-descarga/`), pinned to version 1.2.0.
- They type their password themselves and it is not saved.
- FamilySearch used to offer an official export of up to 8 generations, but it is no longer available.
- If they'd rather not use a terminal at all: the free RootsMagic Essentials program signs in to FamilySearch, downloads their ancestors and exports a GEDCOM. The steps are in the guide page above.

Ask them to **open a terminal in the repository folder** and type:

```bash
python3 descargar/familysearch.py
```

On Windows: `py descargar\familysearch.py`. The script asks how many generations to download (10 is a good start; the prompts follow the system language). Depending on the size of the tree it takes 5 to 40 minutes.

- **Claude Code:** the `!` prefix does not give an interactive terminal for the password, so it has to be a separate terminal.
- **When it finishes:** ask them to tell you, then check that `mis_datos/arbol.ged` exists.
- **If it fails:** read `mis_datos/descarga.log` for the error. It is usually a wrong password, the connection or a FamilySearch rate limit.

### 4. Check the file

```bash
python3 atlas.py check mis_datos/arbol.ged
```

It prints JSON. If `ok` is `false` or there are serious `avisos` (warnings), fix them before going on:

- **Confirm the root.** The atlas is built around `raiz.nombre`: ask them whether that is them, or the person they want at the centre.
  - If not: `python3 atlas.py people mis_datos/arbol.ged --buscar "Name"`, then pass `--raiz @I123@` or `--raiz fs:XXXX-XXX` to every command.
- **`raiz_sin_padres`:** the chosen root is almost certainly wrong. Find the right one as above.
- **`lugares_vagos` or `pocos_lugares`:** their file has no coordinates (true of Ancestry, MyHeritage and most programs). Without coordinates the map shows only circles per state, with no migration lines. Offer step 5.
- **`pocos_ancestros`:** the atlas will look empty. Suggest downloading more generations (step 9).

### 5. Place the towns (only if needed, with permission)

Ask permission, then run:

```bash
python3 atlas.py geocode mis_datos/arbol.ged --si
```

- **What is sent:** only each place's text, like "Cerralvo, Nuevo León, México", to OpenStreetMap.
- **How long:** about one second per distinct place (500 places, about 10 minutes). Tell them first.
- **Where it goes:** `mis_datos/lugares.csv`, which `build` uses automatically.
- **If it is interrupted:** run it again; it resumes where it stopped.
- **What it can't find:** the place is left with `fuente=sin-resultado`. If a few frequent ones are missing, you can look up their coordinates and fill in `lat` and `lon` in the CSV. Don't guess: if you're unsure, leave them empty.

### 6. Build

```bash
python3 atlas.py build mis_datos/arbol.ged -o mis_datos/atlas.html
```

Add `--raiz …` if you changed the root, and `--idioma en` for English. Other useful options: ask for the family name, or infer it from the root's surnames if it's obvious.

- `--familia "Surname Surname"`
- `--titulo "…"`

It takes seconds. Open the page.

### 7. Tell them what you found

Use the JSON from `check` to give them 3 or 4 concrete facts that make them want to explore. For example:

- how many ancestors and generations they have;
- the earliest year;
- the countries they come from;
- the ancestor with the most paths.

Tell them how to use the page:

- **Map:** drag to move it; Ctrl + scroll or pinch to zoom; the + and − buttons.
- **Views:** the view buttons; "follow the story with the camera".
- **People:** tap a dot to see that person's details; the search box at the top right.
- **Tours:** "show this century on the map" in each chapter.
- **Video:** the "Save video" button records the whole animation (about 30 s) as an MP4 they can send on WhatsApp.

If you can take screenshots, check that the page looks right.

### 8. Personalise (if they want)

- **Featured people:** a conquistador, a founder, someone the family talks about. Create `mis_datos/destacados.txt` in the format of [ejemplos/destacados_ficticios.txt](ejemplos/destacados_ficticios.txt), one per line: `ID or name | note`. Then use `--destacados mis_datos/destacados.txt`. The page shows the chain that links them to that person and the link with the fewest sources.
- **Historical regions:** for example, grouping the north-eastern states together. Create a JSON like [ejemplos/regiones_ejemplo.json](ejemplos/regiones_ejemplo.json) and use `--regiones`. State codes are ISO 3166-2 (`MX-NLE`, `ES-SE`, `US-TX`).
- **Fixing a place:** edit `mis_datos/lugares.csv`. The `lugar` column must match the GEDCOM text exactly.

### 9. More generations (FamilySearch)

Ask them to run, in their terminal:

```bash
python3 descargar/familysearch.py --ampliar 6
```

It downloads 6 more generations above every ancestor with no parents and merges them into the tree; the previous version is kept in `mis_datos/arbol_anterior.ged`. Then repeat steps 4 to 6. They can repeat this as long as FamilySearch has more.

### 10. Sharing

- The page is a single HTML file that works offline. They can send it by email, WhatsApp or a USB stick.
- Living people appear without names: as "your mother", with the decade instead of the exact year.
- If they want it online, help only if they ask (rule 5).

## Command reference

| Command (Spanish alias) | What it does |
|---|---|
| `python3 atlas.py demo [-o file] [--idioma en]` | Example page with the fictional family |
| `python3 atlas.py check FILE [--raiz R]` (`revisar`) | JSON diagnosis: root, ancestors, generations, places, warnings, next step. Exits with code 1 on a serious problem. |
| `python3 atlas.py people FILE --buscar TEXT` (`personas`) | Lists people with their GEDCOM and FamilySearch IDs |
| `python3 atlas.py build FILE [options]` (`construir`) | Builds the page. See `--help`. |
| `python3 atlas.py geocode FILE --si` (`ubicar`) | Looks up coordinates on OpenStreetMap; only with permission |
| `python3 atlas.py places FILE` (`lugares`) | Lists in `lugares.csv` the places without coordinates, to fill in by hand |
| `python3 atlas.py frontier FILE` (`frontera`) | FamilySearch IDs of the ancestors with no parents |
| `python3 descargar/familysearch.py [N] [--ampliar N]` | FamilySearch download; only the person, in their own terminal |

## Common problems

| Symptom | What to do |
|---|---|
| `La raíz … es ambigua` (ambiguous root) | Use `people --buscar` and pass the exact ID with `--raiz` |
| The map has almost no lines | Coordinates are missing: step 5 |
| A town shows up in another country | Fix its row in `mis_datos/lugares.csv`, or add it with the correct lat and lon |
| Garbled accents in names | The reader detects UTF-8, UTF-16, ANSEL and Windows-1252. If it still fails, ask them to export again choosing UTF-8. |
| The FamilySearch download stops | Run it again; check `mis_datos/descarga.log` |
| The page is heavy (over 15 MB) | Normal with more than 10,000 ancestors; it still works |

## If you change the code

- **Layout:**
  - `atlas/` is dependency-free Python: `gedcom.py` reads the GEDCOM, `geo.py` places towns, `modelo.py` computes everything, `pagina.py` assembles the HTML.
  - The page lives in `atlas/plantilla/`: `index.html`, `estilo.css` and `app.js` (D3 on a canvas).
  - Fixed text in the HTML is written as `[[español|English]]`; in `app.js`, as `tr('es','en')`.
  - Code and comments are in Spanish: keep that convention.
- **Tests:** `python3 -m unittest discover pruebas`.
- **Test data:**
  - Use only the fictional family (`herramientas/generar_demo.py` regenerates it).
  - Never commit real people's trees.
- **Browser version:** `docs/make/` loads `atlas/web.py` in Pyodide from `docs/make/atlas.zip`. After changing anything in `atlas/`, run `python3 herramientas/construir_web.py`; a test fails if the zip is stale.
- **Published demos:** `python3 atlas.py demo --idioma es --cta -o docs/index.html` and `python3 atlas.py demo --idioma en --cta -o docs/en.html`.
