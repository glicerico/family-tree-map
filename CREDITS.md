# Credits

| Component | Use | Licence |
|---|---|---|
| [Natural Earth](https://www.naturalearthdata.com/) — *Admin 0 Countries* 1:50m y *Admin 1 States, Provinces* 1:10m (v5) | Base map; country and state names in several languages (`atlas/recursos/`) | Public domain |
| [D3](https://d3js.org/) 7.9.0 | Charts and map projection (`atlas/vendor/d3.min.js`) | ISC — `atlas/vendor/LICENSE-d3.txt` |
| [topojson-client](https://github.com/topojson/topojson-client) 3.1.0 | Reading the base map (`atlas/vendor/topojson-client.min.js`) | ISC — `atlas/vendor/LICENSE-topojson-client.txt` |
| [mapshaper](https://github.com/mbloch/mapshaper) | Simplifying the base map (only when preparing it; not included) | MPL-2.0 |
| [getmyancestors](https://github.com/Linekio/getmyancestors) 1.2.0 | FamilySearch download; installed separately in `.venv-descarga/`, not included | GPL |
| [OpenStreetMap Nominatim](https://nominatim.org/) | Optional coordinate lookup (`geocode` / `ubicar`) | Data © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright) |
| [Fraunces](https://fonts.google.com/specimen/Fraunces) y [Hanken Grotesk](https://fonts.google.com/specimen/Hanken+Grotesk) | Typefaces, loaded from Google Fonts when online (system fonts otherwise) | SIL Open Font License |

The historical events, place aliases, founding dates and casta definitions were written for this project from general reference sources and are distributed under the same MIT licence as the code.

The family in `ejemplos/familia_ficticia.ged` is invented: any resemblance to real people is coincidental. The places and historical context are real.
