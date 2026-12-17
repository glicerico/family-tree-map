#!/usr/bin/env bash
# Regenera el mapa base de atlas/recursos/ a partir de Natural Earth. Solo hace falta si quieres
# cambiar la resolución o actualizar los datos; el repositorio ya trae el resultado.
#
# Requisitos: node/npx (para mapshaper) y los shapefiles de Natural Earth v5:
#   https://www.naturalearthdata.com/downloads/50m-cultural-vectors/   (Admin 0 – Countries)
#   https://www.naturalearthdata.com/downloads/10m-cultural-vectors/   (Admin 1 – States, Provinces)
# Uso: bash herramientas/preparar_mapa.sh carpeta/ne_50m_admin_0_countries.shp carpeta/ne_10m_admin_1_states_provinces.shp
set -euo pipefail
PAISES="$1"; ESTADOS="$2"
DEST="${DEST:-$(cd "$(dirname "$0")/.." && pwd)/atlas/recursos}"
MS="${MAPSHAPER:-npx --yes mapshaper@0.6}"

# Países: id ISO de dos letras (con arreglos para Francia, Noruega y Kosovo), nombres es/en
$MS -i "$PAISES" encoding=utf8 \
  -each 'id = ISO_A2_EH != "-99" ? ISO_A2_EH : (ISO_A2 != "-99" ? ISO_A2 : (ADM0_A3 == "KOS" ? "XK" : ADM0_A3))' \
  -each 'es = NAME_ES || NAME, en = NAME_EN || NAME' \
  -filter-fields id,es,en -rename-layers paises \
  -simplify 35% keep-shapes -o "$DEST/paises.topo.json" format=topojson quantization=1e5
$MS -i "$PAISES" encoding=utf8 \
  -each 'id = ISO_A2_EH != "-99" ? ISO_A2_EH : (ISO_A2 != "-99" ? ISO_A2 : (ADM0_A3 == "KOS" ? "XK" : ADM0_A3))' \
  -points inner -each 'lat = this.y, lon = this.x' \
  -filter-fields id,lat,lon,CONTINENT,NAME,NAME_LONG,ADMIN,SOVEREIGNT,FORMAL_EN,NAME_ALT,NAME_ES,NAME_EN,NAME_PT,NAME_FR,NAME_DE,NAME_IT,NAME_NL,NAME_PL,NAME_SV,NAME_HU \
  -o "$DEST/paises.csv" format=csv

# Estados y provincias: id ISO 3166-2, país, nombres es/en
$MS -i "$ESTADOS" encoding=utf8 \
  -each 'id = iso_3166_2, p = iso_a2, es = name_es || name, en = name_en || name' \
  -filter-fields id,p,es,en -rename-layers estados \
  -simplify 2.2% weighted keep-shapes -o "$DEST/estados.topo.json" format=topojson quantization=1e5
$MS -i "$ESTADOS" encoding=utf8 -points inner -each 'lat = this.y, lon = this.x' \
  -filter-fields iso_3166_2,iso_a2,lat,lon,name,name_alt,name_local,woe_name,gn_name,name_es,name_en,name_pt,name_fr,name_de,name_it,postal,type_en \
  -o "$DEST/estados.csv" format=csv

echo "Listo. Revisa a mano la fila MX-DIF de estados.csv (Natural Earth la llama «México»; debe ser «Ciudad de México»)."
