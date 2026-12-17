# Getting your family tree as a GEDCOM file

*En español: [obtener-tus-datos.md](obtener-tus-datos.md).*

**Prefer pictures?** The same steps, laid out visually: [glicerico.github.io/family-tree-map/guide](https://glicerico.github.io/family-tree-map/guide/?lang=en). Once you have the file you can also skip the terminal and [make your map in the browser](https://glicerico.github.io/family-tree-map/make/).

GEDCOM (`.ged`) is the standard format for exchanging family trees. Save yours as `mis_datos/arbol.ged` inside this folder; `mis_datos/` is never uploaded to git.

Then run `python3 atlas.py check mis_datos/arbol.ged`. If it says coordinates are missing, go to [Places without coordinates](#places-without-coordinates).

## FamilySearch

FamilySearch used to offer an official export of up to 8 generations, but its page says it is no longer available. There are two ways:

### 1. getmyancestors (recommended)

[getmyancestors](https://github.com/Linekio/getmyancestors) is a free (GPL), unofficial program that logs in to FamilySearch with your account and downloads your ancestors.

- It brings 10 or more generations.
- It includes coordinates, sources and notes.
- With `--ampliar` it keeps climbing your branches.

On Ubuntu, Debian or Mint, first install `python3-venv` (`sudo apt install python3-venv`). Then, in a terminal opened in the repository folder:

```bash
python3 descargar/familysearch.py          # Windows: py descargar\familysearch.py
```

The script does this:

1. Creates a separate environment and installs getmyancestors 1.2.0.
2. Asks how many generations you want (just type a number).
3. Lets getmyancestors ask for your username and password directly; they are not saved.

The download goes gently, about 3 requests per second. With 10 generations it takes 5 to 40 minutes.

To keep climbing later:

```bash
python3 descargar/familysearch.py --ampliar 6
```

To start from someone else (a grandparent, for example): `python3 descargar/familysearch.py 10 --persona XXXX-XXX`. The ID is in the address of their FamilySearch profile.

### 2. FamilySearch-certified programs

**RootsMagic**, **Ancestral Quest** and other programs in the [FamilySearch solutions gallery](https://www.familysearch.org/en/innovate/solutions-gallery/) connect through the official login. They can import your tree and then export it to GEDCOM. This route usually loses the coordinates: run `geocode` afterwards.

## Ancestry

1. Go to **Trees** and choose your tree.
2. From the tree menu, open **Tree Settings**.
3. On the right, under *Manage your tree*, click **Export tree** and confirm.
4. When it has been prepared, click **Download your GEDCOM file**.

Only the tree's owner can export it. The file has no coordinates: run `geocode`.

## MyHeritage

1. On the **Family tree** tab, open **Manage trees**.
2. Next to the tree's name, click **Export to GEDCOM**.
3. You'll get the file by email or as a download.

No coordinates: run `geocode`.

## Findmypast

In your list of trees, use the **export** icon and download the GEDCOM when it is ready.

## Geni, WikiTree and other sites

Look for **Export GEDCOM** or **Download GEDCOM** on your tree's or your profile's page. On some sites the export is partial or needs a paid account.

## Desktop programs

| Program | Menu |
|---|---|
| Gramps | Family Trees → Export… → GEDCOM |
| RootsMagic | File → Export → GEDCOM |
| Family Tree Maker | File → Export → GEDCOM 5.5 |
| Heredis | File → Export → GEDCOM |
| MacFamilyTree | Export → GEDCOM |
| Legacy | File → Export → GEDCOM |

If the program lets you choose the encoding, choose **UTF-8**. The atlas also reads ANSEL, Windows-1252 and UTF-16.

## Places without coordinates

The map needs each place's latitude and longitude to draw the lines between generations.

- **FamilySearch:** includes them.
- **Almost everything else:** stores only the text, like "Cerralvo, Nuevo León, México".

Without coordinates the atlas still works, but each ancestor is drawn as a circle at the centre of their state or country, and there are no lines.

To place them:

```bash
python3 atlas.py geocode mis_datos/arbol.ged
```

**What it does:**

- Looks up each distinct place on [OpenStreetMap](https://www.openstreetmap.org/), one query per second.
- Sends only the place's text: never a person's name or a date.
- Understands historical names: "Monterrey, Nuevo Reino de León, Nueva España" is searched as "Monterrey, Nuevo León, México".
- When a name exists in several places, prefers the one closest to the other places of that region.

**What it does with the results:**

- Saves them in `mis_datos/lugares.csv`, which the atlas picks up on its own.
- If it is interrupted, running it again resumes where it stopped.
- Places it can't find are marked `sin-resultado` ("no result"). You can fill in their `lat` and `lon` by hand, copying them from any map.

**To fill everything in by hand** without going online: `python3 atlas.py places mis_datos/arbol.ged` writes the pending places to `lugares.csv`.
