# Atlas ancestral (English)

**Turn your family tree into an animated map of your family's history.**

Each dot is an ancestor alive in that year. Each line joins a parent's birthplace to their child's. Press *play* and watch your family cross oceans, found towns and move between regions, century after century. Drag the map, zoom in and tap anyone to meet them.

![Atlas of a fictional family](docs/captura.png)

**[See the demo with a fictional family →](docs/index.html)**

Your atlas also includes:

- Your family's story, century by century.
- Your four grandparents' branches.
- The migration routes that brought your family together.
- Automatic findings:
  - the ancestor you descend from by the most paths ("pedigree collapse");
  - your earliest ancestor;
  - the furthest birthplace;
  - the most recent arrival;
  - couples who were related to each other.
- A 10-generation fan chart and where each generation came from.
- Research clues:
  - ancestors with no parents;
  - impossible dates;
  - misplaced coordinates;
  - people with no sources.
- Colonial *casta* labels explained, if your records have them.

Everything ends up in **one self-contained HTML file** that works offline.

## The easy way: ask your AI agent

If you use a coding agent (Claude Code, Codex, Cursor, Gemini CLI, Copilot…):

1. Download this repository.
2. Open the folder with your agent.
3. Tell it:

> **Read AGENTS.md and help me create my family atlas. Please talk to me in English.**

[AGENTS.md](AGENTS.md) is written in Spanish, but agents follow it in any language.

The agent checks your setup, shows you the demo and asks where your tree lives. Then it guides you through getting the data, checks the file, places your towns on the map and builds your page.

**Your password never goes through the agent:** for FamilySearch, you run the download yourself in your own terminal.

## Doing it yourself

You need **Python 3.8+** and nothing else.

```bash
python3 atlas.py demo -o mis_datos/demo.html --idioma en      # try the fictional family
python3 atlas.py check mis_datos/arbol.ged                     # diagnose your GEDCOM
python3 atlas.py geocode mis_datos/arbol.ged                   # only if your file has no coordinates
python3 atlas.py build mis_datos/arbol.ged --idioma en -o mis_datos/atlas.html
```

**Getting a GEDCOM** (details in [guias/datos.md](guias/datos.md)):

| Where your tree lives | How to get it |
|---|---|
| **FamilySearch** | `python3 descargar/familysearch.py`, run in your own terminal. It uses the open-source, unofficial [getmyancestors](https://github.com/Linekio/getmyancestors). |
| **Ancestry** | Trees → your tree → Tree Settings → Export tree |
| **MyHeritage** | Family tree → Manage trees → Export to GEDCOM |
| **Desktop programs** | File → Export → GEDCOM |

Most exports other than FamilySearch's carry place names without coordinates. `geocode` looks them up on OpenStreetMap Nominatim, one per second, sending only the place text. It never sends names or dates, and it asks first.

## Privacy

- **Building the atlas never touches the internet.**
- **Living people are hidden by default:** anyone with no death record who was born less than 100 years ago. They appear as "your mother" or "your grandfather", with only the decade and the state.
- **Your FamilySearch password** is typed only by you and is never stored.
- **The generated HTML does contain your ancestors' names.** Share it as you see fit.

## License

MIT. Base map: Natural Earth (public domain). Charts: D3 and topojson-client (ISC). See [CREDITOS.md](CREDITOS.md).
