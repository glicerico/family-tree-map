# Créditos

| Componente | Uso | Licencia |
|---|---|---|
| [Natural Earth](https://www.naturalearthdata.com/) — *Admin 0 Countries* 1:50m y *Admin 1 States, Provinces* 1:10m (v5) | Mapa base, nombres de países y estados en varios idiomas (`atlas/recursos/`) | Dominio público |
| [D3](https://d3js.org/) 7.9.0 | Gráficas y proyección del mapa (`atlas/vendor/d3.min.js`) | ISC — `atlas/vendor/LICENSE-d3.txt` |
| [topojson-client](https://github.com/topojson/topojson-client) 3.1.0 | Lectura del mapa base (`atlas/vendor/topojson-client.min.js`) | ISC — `atlas/vendor/LICENSE-topojson-client.txt` |
| [mapshaper](https://github.com/mbloch/mapshaper) | Simplificación del mapa base (solo al prepararlo, no se incluye) | MPL-2.0 |
| [getmyancestors](https://github.com/Linekio/getmyancestors) 1.2.0 | Descarga desde FamilySearch; se instala aparte en `.venv-descarga/`, no se incluye | GPL |
| [OpenStreetMap Nominatim](https://nominatim.org/) | Búsqueda opcional de coordenadas (`ubicar`) | Datos © colaboradores de OpenStreetMap, [ODbL](https://www.openstreetmap.org/copyright) |
| [Fraunces](https://fonts.google.com/specimen/Fraunces) y [Hanken Grotesk](https://fonts.google.com/specimen/Hanken+Grotesk) | Tipografías, cargadas desde Google Fonts si hay conexión (si no, se usan las del sistema) | SIL Open Font License |

Los textos de sucesos históricos, alias de lugares, fechas de fundación y definiciones de castas se escribieron para este proyecto a partir de fuentes de consulta general y se distribuyen bajo la misma licencia MIT que el código.

La familia de `ejemplos/familia_ficticia.ged` es inventada: cualquier parecido con personas reales es coincidencia. Los lugares y el contexto histórico sí son reales.
