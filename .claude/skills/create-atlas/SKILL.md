---
name: create-atlas
description: Guide the person through building their family atlas (an animated map of their ancestors) from FamilySearch, Ancestry, MyHeritage or a GEDCOM file. Use it when they ask to create, update or extend their atlas, download their tree, or place their towns on the map.
---

Follow AGENTS.md (at the repository root) from the step that applies, talking to the person in their own language:

- New person: step 0 → 1 (demo) → 2 (where their data lives).
- They already have `mis_datos/arbol.ged`: step 4 (`python3 atlas.py check mis_datos/arbol.ged`).
- They want more generations: step 9 (they run the download in their own terminal).

Remember the rules: never ask for their password; run `geocode` only with permission; data in `mis_datos/` never leaves their computer.
