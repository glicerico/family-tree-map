"""Coordenadas para lugares que el GEDCOM trae solo como texto.

Los archivos de Ancestry, MyHeritage, Gramps y otros programas suelen traer «Cerralvo, Nuevo León,
México» sin latitud ni longitud. Este módulo mantiene un CSV (lugares.csv, junto al GEDCOM) con
una fila por lugar y, si la persona lo autoriza, consulta los que falten en OpenStreetMap
Nominatim. Solo se envía el texto del lugar: nunca nombres de personas, fechas ni el archivo.

Normas de uso de Nominatim que se respetan: una petición por segundo como máximo, un
User-Agent que identifica al programa, y cada respuesta se guarda para no repetir la consulta.
https://operations.osmfoundation.org/policies/nominatim/
"""
import csv
import json
import math
import os
import re
import time
import urllib.parse
import urllib.request

from .geo import normal


CAMPOS = ["lugar", "lat", "lon", "nombre", "fuente"]
URL = "https://nominatim.openstreetmap.org/search"
AGENTE = "family-tree-map/1.0 (+https://github.com/glicerico/family-tree-map)"
# solo localidades: nunca calles, edificios ni divisiones grandes («Sombrerete» también es una calle)
SIRVE = {"city", "town", "village", "hamlet", "municipality", "locality", "county", "suburb", "quarter",
         "neighbourhood", "city_district", "borough", "district", "isolated_dwelling", "farm", "island", "parish"}


def leer_csv(ruta):
    filas = {}
    if ruta and os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as fh:
            for r in csv.DictReader(l for l in fh if l.strip() and not l.startswith("#")):
                if r.get("lugar"):
                    filas[r["lugar"]] = {k: (r.get(k) or "") for k in CAMPOS}
    return filas


def escribir_csv(ruta, filas):
    os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    tmp = ruta + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        fh.write("# Coordenadas de tus lugares para Family Tree Map. Puedes editar lat/lon a mano:\n"
                 "# la columna lugar debe quedar idéntica al texto del GEDCOM. fuente: osm = OpenStreetMap,\n"
                 "# sin-resultado = no se encontró (llénalo tú o déjalo vacío), vacía = pendiente.\n")
        w = csv.DictWriter(fh, fieldnames=CAMPOS)
        w.writeheader()
        for r in filas.values():
            w.writerow(r)
    os.replace(tmp, ruta)


def pendientes(personas, cola, mundo):
    """Lugares de los ancestros sin coordenada precisa, del más frecuente al menos."""
    cuenta = {}
    for x in cola:
        for e in personas[x]["eventos"]:
            if e.get("lugar"):
                r = mundo.resolver(e["lugar"], e.get("lat"), e.get("lon"))
                if r["lat"] is None or r.get("aprox") or r.get("como") == "descartado":
                    if mundo.leer_texto(e["lugar"])[2] in ("pais", "estado"):
                        continue  # «España» o «Jalisco, México»: no hay un punto que buscar
                    cuenta[e["lugar"]] = cuenta.get(e["lugar"], 0) + 1
    return sorted(cuenta.items(), key=lambda kv: -kv[1])


def _consultar(params, idioma, contacto):
    q = dict(params, format="jsonv2", limit=5, addressdetails=1)
    if contacto:
        q["email"] = contacto
    req = urllib.request.Request(URL + "?" + urllib.parse.urlencode(q),
                                 headers={"User-Agent": AGENTE, "Accept-Language": idioma})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


PREFIJO_COLONIAL = re.compile(r"^(real( y minas)?( de minas)?|minas|villa|ciudad|pueblo|presidio|mision|misión|hacienda|"
                              r"rancho|valle|puerto|parroquia|parish of|town of|city of)( de los| de las| del| de la| de| of)? ",
                              re.I)


def cola(lugar):
    """«Cerralvo, Nuevo Reino de León, Nueva España» -> «nuevo reino de leon, nueva espana»"""
    partes = [normal(p) for p in lugar.split(",") if p.strip()]
    return ", ".join(partes[1:]) if len(partes) > 1 else None


def _km(a, b):
    return math.dist(a, (b[0], (b[1] - a[1]) * math.cos(math.radians(a[0])) + a[1])) * 111


def consultas(lugar, mundo):
    """Las consultas a Nominatim para un lugar, de la más probable a la menos (como máximo tres)."""
    paises, estado, _ = mundo.leer_texto(lugar)
    partes = [p.strip() for p in lugar.split(",") if p.strip()]
    codigos = ",".join(p.lower() for p in (paises or [])[:10])
    out = []
    if partes and paises:
        # versión moderna: «Monterrey, Nuevo Reino de León, Nueva España» -> «Monterrey, Nuevo León, México»
        moderno = [partes[0]] + ([mundo.nombre_de_estado(estado)] if estado else []) + [mundo.nombre_de_pais(paises[0])]
        out.append({"q": ", ".join(moderno), "countrycodes": codigos})
    out.append({"q": lugar})
    sin_prefijo = PREFIJO_COLONIAL.sub("", partes[0]) if partes else ""
    if partes and sin_prefijo != partes[0] and paises:
        out.append({"q": ", ".join([sin_prefijo] + ([mundo.nombre_de_estado(estado)] if estado else [])
                                   + [mundo.nombre_de_pais(paises[0])]), "countrycodes": codigos})
    return out


def evaluar(resultados, lugar, mundo, cerca=None):
    """Elige entre las respuestas de UNA consulta.

    -> ("ok", punto): el lugar está resuelto; ("reserva", punto): cae fuera del estado que nombra el
    texto, se usa solo si ninguna otra consulta da algo mejor; None: nada sirve.
    punto = (lat, lon, nombre)
    """
    paises, estado, _ = mundo.leer_texto(lugar)
    partes = [p.strip() for p in lugar.split(",") if p.strip()]
    validos, reserva = [], None
    for r in resultados:
        tipo = r.get("addresstype") or r.get("type")
        cc = (r.get("address") or {}).get("country_code", "").upper()
        if tipo not in SIRVE:
            continue
        if paises and cc and cc not in paises:
            continue
        punto = (round(float(r["lat"]), 5), round(float(r["lon"]), 5), r.get("name") or partes[0])
        if estado:  # si el texto nombra un estado, se prefiere un resultado dentro de él
            est = mundo.estado_en(punto[0], punto[1], mundo.estado[estado]["p"])
            if est and est != estado:
                reserva = reserva or punto
                continue
        validos.append(punto)
    if validos:
        if not cerca:
            return ("ok", validos[0])
        mejor = min(validos, key=lambda pt: _km(cerca[:2], pt))
        if _km(cerca[:2], mejor) <= cerca[2]:
            return ("ok", mejor)
        return None  # un homónimo lejano: mejor dejarlo sin ubicar que ponerlo en otra región
    return ("reserva", reserva) if reserva else None


def buscar(lugar, mundo, idioma="es", contacto=None, pausa=1.1, cerca=None):
    """-> (lat, lon, nombre) o None. Hace como máximo tres consultas.

    cerca: (lat, lon, radio_km) de los lugares con la misma «cola» de texto: entre homónimos gana el más
    cercano, y si ninguno cae dentro del radio el lugar se deja sin ubicar.
    """
    reserva = None
    for i, params in enumerate(consultas(lugar, mundo)):
        if i:
            time.sleep(pausa)
        r = evaluar(_consultar(params, idioma, contacto), lugar, mundo, cerca)
        if r and r[0] == "ok":
            return r[1]
        if r:
            reserva = reserva or r[1]
    return None if cerca else reserva


class Contexto:
    """Dónde están los lugares ya ubicados que comparten la «cola» del texto, para elegir entre homónimos."""

    def __init__(self, personas, ids, mundo):
        self.pts = {}
        for x in ids:
            for e in personas[x]["eventos"]:
                if e.get("lugar") and cola(e["lugar"]):
                    r = mundo.resolver(e["lugar"], e.get("lat"), e.get("lon"))
                    if r["lat"] is not None and not r.get("aprox") and r.get("como") != "descartado":
                        self.agregar(e["lugar"], r["lat"], r["lon"])

    def agregar(self, lugar, lat, lon):
        if cola(lugar):
            self.pts.setdefault(cola(lugar), []).append((lat, lon))

    def cerca(self, lugar):
        pts = self.pts.get(cola(lugar) or "", [])
        if len(pts) < 2:
            return None
        c = (sorted(p[0] for p in pts)[len(pts) // 2], sorted(p[1] for p in pts)[len(pts) // 2])
        dist = sorted(_km(c, p) for p in pts)
        return c + (max(250, 3 * dist[len(dist) // 2]),)
