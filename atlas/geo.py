"""Geografía: país y estado de cada lugar, a partir del texto y de las coordenadas.

- Las coordenadas se ubican en polígonos de Natural Earth (punto en polígono).
- El texto se compara con nombres de países y estados en varios idiomas y con
  nombres históricos (Nueva España, Prusia, Castilla…).
- Si texto y coordenadas no coinciden (p. ej. "Monterrey, Nuevo Reino de León"
  geocodificado en León, España), la coordenada se corrige o se descarta.
"""
import csv
import json
import math
import os
import re
import unicodedata

RECURSOS = os.path.join(os.path.dirname(__file__), "recursos")


def normal(s):
    """minúsculas, sin acentos ni signos, espacios simples"""
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[\[\]().;:¿?!¡\"']", " ", s)
    s = s.replace("-", " ").replace("_", " ")
    return re.sub(r"\s+", " ", s).strip()


def haversine(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * math.asin(min(1, math.sqrt(h)))


PREFIJO = re.compile(r"^(the )?(kingdom|reino|regno|royaume|republic|republica|virreinato|viceroyalty|provincia|province|"
                     r"colony|colonia|state|estado|territory|territorio|empire|imperio|duchy|ducado|county|condado|"
                     r"principality|principado|commonwealth|grand duchy|gran ducado)( of| de| del| de la| di| du)? ")


def _sin_prefijo(x):
    return PREFIJO.sub("", x)


def leer_json(ruta):
    with open(ruta, encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------- TopoJSON
def _decodificar(topo):
    tr = topo.get("transform")
    arcos = []
    for arco in topo["arcs"]:
        x = y = 0
        pts = []
        for p in arco:
            if tr:
                x += p[0]
                y += p[1]
                pts.append((x * tr["scale"][0] + tr["translate"][0], y * tr["scale"][1] + tr["translate"][1]))
            else:
                pts.append((p[0], p[1]))
        arcos.append(pts)
    return arcos


def _anillo(arcos, idx):
    out = []
    for i in idx:
        a = arcos[i] if i >= 0 else arcos[~i][::-1]
        out.extend(a if not out else a[1:])
    return out


class _Poligonos:
    def __init__(self, ruta, objeto):
        topo = leer_json(ruta)
        arcos = _decodificar(topo)
        self.items = []
        for g in topo["objects"][objeto]["geometries"]:
            if g.get("type") == "Polygon":
                polys = [g["arcs"]]
            elif g.get("type") == "MultiPolygon":
                polys = g["arcs"]
            else:
                continue
            anillos = [_anillo(arcos, r) for poly in polys for r in poly]
            anillos = [r for r in anillos if len(r) > 2]
            if not anillos:
                continue
            xs = [p[0] for r in anillos for p in r]
            ys = [p[1] for r in anillos for p in r]
            self.items.append((g["properties"], (min(xs), min(ys), max(xs), max(ys)), anillos))

    def buscar(self, lon, lat, filtro=None):
        for props, (x0, y0, x1, y1), anillos in self.items:
            if not (x0 <= lon <= x1 and y0 <= lat <= y1):
                continue
            if filtro and not filtro(props):
                continue
            dentro = False
            for r in anillos:
                j = len(r) - 1
                for i in range(len(r)):
                    xi, yi = r[i]
                    xj, yj = r[j]
                    if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / ((yj - yi) or 1e-12) + xi:
                        dentro = not dentro
                    j = i
            if dentro:
                return props
        return None


# ---------------------------------------------------------------- mundo
# nombres en inglés más naturales en una frase que los de Natural Earth
CORTO_EN = {"US": "United States", "CZ": "Czechia", "DO": "Dominican Republic", "CD": "DR Congo"}


class Mundo:
    def __init__(self, idioma="es", correcciones_usuario=None):
        self.idioma = idioma
        self.paises_pol = _Poligonos(os.path.join(RECURSOS, "paises.topo.json"), "paises")
        self.estados_pol = _Poligonos(os.path.join(RECURSOS, "estados.topo.json"), "estados")
        self.pais = {}          # iso -> {es, en, lat, lon, cont}
        self.nombre_pais = {}   # nombre normalizado -> iso
        with open(os.path.join(RECURSOS, "paises.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                iso = r["id"]
                self.pais.setdefault(iso, {"es": r["NAME_ES"] or r["NAME"], "en": CORTO_EN.get(iso) or r["NAME_EN"] or r["NAME"],
                                           "lat": float(r["lat"] or 0), "lon": float(r["lon"] or 0),
                                           "cont": r["CONTINENT"]})
                for k in ("NAME", "NAME_LONG", "ADMIN", "FORMAL_EN", "NAME_ES", "NAME_EN", "NAME_PT",
                          "NAME_FR", "NAME_DE", "NAME_IT", "NAME_NL", "NAME_PL", "NAME_SV", "NAME_HU"):
                    n = normal(r.get(k))
                    if n and len(n) > 2:
                        self.nombre_pais.setdefault(n, iso)
        for n, iso in {"usa": "US", "u s a": "US", "us": "US", "ee uu": "US", "eeuu": "US", "ee uu ": "US",
                       "estados unidos de america": "US", "united states of america": "US",
                       "estados unidos mexicanos": "MX", "republica mexicana": "MX", "mejico": "MX",
                       "espanha": "ES", "brasil": "BR", "deutschland": "DE", "italia": "IT",
                       "uk": "GB", "u k": "GB", "great britain": "GB", "holanda": "NL", "holland": "NL",
                       "republica dominicana": "DO", "peru": "PE", "panama": "PA"}.items():
            self.nombre_pais[n] = iso
        self.con_poligono = {pr["id"] for pr, _, _ in self.paises_pol.items}
        self.estado = {}        # id -> {p, es, en, lat, lon}
        self.nombre_estado = {}  # nombre normalizado -> [ids]
        with open(os.path.join(RECURSOS, "estados.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                eid = r["iso_3166_2"]
                if not eid or eid.startswith("-"):
                    continue
                self.estado[eid] = {"p": r["iso_a2"], "es": r["name_es"] or r["name"],
                                    "en": r["name_en"] or r["name"], "t": r["type_en"],
                                    "lat": float(r["lat"] or 0), "lon": float(r["lon"] or 0)}
                nombres = {r["name"], r["name_es"], r["name_en"], r["name_pt"], r["name_fr"], r["name_de"],
                           r["name_it"], r["woe_name"], r["gn_name"], r["name_local"]}
                nombres |= set((r["name_alt"] or "").split("|"))
                for n in nombres:
                    n = normal(n)
                    if len(n) > 3:
                        lst = self.nombre_estado.setdefault(n, [])
                        if eid not in lst:
                            lst.append(eid)
                # "Provincia de X", "Estado de X", "X Province"
                for n in list(nombres):
                    n = normal(n)
                    for pre in ("provincia de ", "province of ", "estado de ", "state of ", "departamento de "):
                        if n.startswith(pre) and len(n) > len(pre) + 3:
                            self.nombre_estado.setdefault(n[len(pre):], []).append(eid)
        self.alias = []  # (regex, [isos], estado)
        with open(os.path.join(RECURSOS, "alias_historicos.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(l for l in fh if not l.startswith("#")):
                self.alias.append((re.compile(r"\b(?:" + r["patron"] + r")\b"), r["paises"].split("|"),
                                   r["estado"] or None))
        self.correcciones = []
        for ruta in [os.path.join(RECURSOS, "correcciones.csv")] + ([correcciones_usuario] if correcciones_usuario else []):
            if not ruta or not os.path.exists(ruta):
                continue
            with open(ruta, encoding="utf-8") as fh:
                for r in csv.DictReader(l for l in fh if l.strip() and not l.startswith("#")):
                    patron = r.get("patron") or r.get("lugar")
                    if not patron:
                        continue
                    if r.get("patron"):
                        rx = re.compile(r["patron"])
                    else:  # lugares.csv del usuario: texto exacto del lugar
                        rx = re.compile("^" + re.escape(normal(patron)) + "$")
                    try:
                        la, lo = float(r["lat"]), float(r["lon"])
                    except (TypeError, ValueError):
                        continue
                    self.correcciones.append((rx, la, lo, r.get("nombre") or patron))
        self._cache = {}

    def agregar_lugar(self, lugar, lat, lon, nombre=None):
        """Coordenada propia para un lugar (texto exacto), como una fila de lugares.csv."""
        self.correcciones.append((re.compile("^" + re.escape(normal(lugar)) + "$"), float(lat), float(lon), nombre or lugar))
        self._cache = {}

    # -------------------------------------------------------------- nombres
    def nombre_de_pais(self, iso):
        p = self.pais.get(iso)
        return p[self.idioma] if p else iso

    def nombre_de_estado(self, eid):
        e = self.estado.get(eid)
        if not e:
            return eid
        n = re.sub(r"^(Estado|Provincia|Departamento|Región|Comunidad|Principado) de(l)? ", "", e[self.idioma]).strip()
        n = re.sub(r" (State|Province|Department|Region)$", "", n)
        if normal(n) == normal(self.nombre_de_pais(e["p"])):
            t = (e.get("t") or "").lower()
            if self.idioma == "es":
                pre = {"state": "Estado de ", "department": "Departamento de ", "province": "Provincia de "}.get(t)
                n = pre + n if pre else n + " (región)"
            else:
                n = n + " " + (t.title() if t in ("state", "department", "province") else "region")
        return n

    def pais_en(self, lat, lon):
        p = self.paises_pol.buscar(lon, lat)
        return p["id"] if p else None

    def estado_en(self, lat, lon, pais):
        e = self.estados_pol.buscar(lon, lat, (lambda pr: pr.get("p") == pais) if pais else None)
        return e["id"] if e else None

    def _pais_cerca(self, lat, lon, permitidos):
        """¿Cae la coordenada, o algún punto a ~30 km, en uno de los países permitidos?"""
        for dla, dlo in ((0, 0), (.27, 0), (-.27, 0), (0, .3), (0, -.3), (.2, .2), (-.2, -.2), (.2, -.2), (-.2, .2)):
            iso = self.pais_en(lat + dla, lon + dlo)
            if iso in permitidos:
                return True
        return False

    def leer_texto(self, lugar):
        """-> (paises posibles con el principal primero, estado, nivel 'lugar'|'estado'|'pais'|None)"""
        partes = [normal(x) for x in lugar.split(",")]
        partes = [x for x in partes if x]
        if not partes:
            return None, None, None
        completo = " , ".join(partes)
        # nombres históricos (Nueva España, Castilla…)
        alias, estado_alias, resto = None, None, completo
        geo_parte = [False] * len(partes)
        for rx, isos, est in self.alias:
            if rx.search(completo):
                alias = list(isos) if alias is None else ([x for x in alias if x in isos] or alias)
                estado_alias = estado_alias or est
                resto = rx.sub(" ", resto)
                for i, x in enumerate(partes):
                    m = rx.search(x)
                    if m and len(m.group(0)) >= len(x) - 12:
                        geo_parte[i] = True
        # países modernos: componentes exactos ("Kingdom of Mexico" cuenta como México) y,
        # si no hay, palabras sueltas ("Valladolid Spain")
        exactos = [(i, self.nombre_pais[x] if x in self.nombre_pais else self.nombre_pais[_sin_prefijo(x)])
                   for i, x in enumerate(partes) if x in self.nombre_pais or _sin_prefijo(x) in self.nombre_pais]
        for i, _ in exactos:
            geo_parte[i] = True
        palabras = []
        if not exactos:
            toks = re.findall(r"[a-z]+", resto)
            cubierto = [False] * len(toks)
            for n in (4, 3, 2):
                for j in range(len(toks) - n + 1):
                    if " ".join(toks[j:j + n]) in self.nombre_estado:
                        cubierto[j:j + n] = [True] * n
            for n in (4, 3, 2, 1):
                for j in range(len(toks) - n + 1):
                    if any(cubierto[j:j + n]):
                        continue
                    iso = self.nombre_pais.get(" ".join(toks[j:j + n]))
                    if iso and len(" ".join(toks[j:j + n])) > 3 and iso not in palabras:
                        palabras.append(iso)
        pos_pais = max((i for i, _ in exactos), default=None)
        cand = [iso for _, iso in sorted(exactos, reverse=True)] + palabras + (alias or [])
        cand = list(dict.fromkeys(cand))
        # estado o provincia: nunca el primer componente (suele ser la localidad), salvo que
        # sea el único o vaya justo antes del país ("Zacatecas, México")
        estado, pos_estado, region, pos_region = None, None, None, None
        hasta = pos_pais if pos_pais is not None else len(partes)
        for i in range(hasta - 1, -1, -1):
            if i == 0 and len(partes) > 1 and pos_pais != 1 and not PREFIJO.match(partes[0]):
                break
            ids = self.nombre_estado.get(partes[i]) or self.nombre_estado.get(_sin_prefijo(partes[i])) or []
            if cand:
                ids = [e for e in ids if self.estado[e]["p"] in cand]
            ids = list(dict.fromkeys(ids))
            if not ids or len({self.estado[e]["p"] for e in ids}) != 1:
                continue
            if region:
                ids = [e for e in ids if e in region] or ids
            geo_parte[i] = True
            if len(ids) == 1:
                estado, pos_estado = ids[0], i
                break
            # nombre de una región que agrupa varias provincias («Cataluña», «Castilla y León»):
            # se sigue buscando la provincia a la izquierda
            region, pos_region = set(ids), i
        if estado is None and region:
            pos_estado = pos_region
        if estado is None and estado_alias:
            estado = estado_alias
        if estado and estado in self.estado:
            pe = self.estado[estado]["p"]
            cand = [pe] + [c for c in cand if c != pe]
        # nivel de precisión
        if all(geo_parte):
            nivel = "estado" if (pos_estado is not None or estado_alias) else ("pais" if cand else "lugar")
        elif geo_parte[0]:
            nivel = "estado" if pos_estado == 0 else "pais"
        else:
            nivel = "lugar"
        self._explicito = bool(exactos or palabras or alias)
        return (cand or None), estado, nivel

    # -------------------------------------------------------------- resolver
    def resolver(self, lugar, lat=None, lon=None):
        """-> dict(lat, lon, pais, estado, nivel, como) ; como: None | 'corregido' | 'descartado' | 'texto'"""
        clave = (lugar, lat, lon)
        if clave in self._cache:
            return self._cache[clave]
        r = self._resolver(lugar, lat, lon)
        self._cache[clave] = r
        return r

    def _resolver(self, lugar, lat, lon):
        out = {"lat": lat, "lon": lon, "pais": None, "estado": None, "nivel": None, "como": None}
        if lugar and re.search(r"www\.|https?://|\bunknown\b|desconocid|\bdeceased\b", lugar, re.I):
            lugar = None
        if not lugar and lat is None:
            return out
        paises, estado, nivel = self.leer_texto(lugar) if lugar else (None, None, None)
        explicito = bool(lugar) and self._explicito
        out["nivel"] = nivel or ("lugar" if lat is not None else None)
        n = normal(lugar) if lugar else ""
        # 1. correcciones conocidas
        for rx, fla, flo, nombre in self.correcciones:
            if n and rx.search(n):
                if lat is None or haversine((lat, lon), (fla, flo)) > 150:
                    out.update(lat=fla, lon=flo, como="corregido" if lat is not None else "texto",
                               antes=[round(lat, 2), round(lon, 2)] if lat is not None else None, nombre=nombre)
                    lat, lon = fla, flo
                break
        # 2. coherencia texto/coordenada
        if lat is not None:
            cp = self.pais_en(lat, lon)
            if out["como"] or not explicito or (paises and not any(p in self.con_poligono for p in paises)):
                # coordenada ya corregida, país deducido solo por un nombre de estado ambiguo
                # ("Guadalajara") o país sin polígono (Gibraltar, Vaticano): no se comprueba
                paises_chk = None
            else:
                paises_chk = paises
            if paises_chk and cp and cp not in paises_chk and not self._pais_cerca(lat, lon, paises_chk):
                out.update(lat=None, lon=None, como="descartado", antes=[round(lat, 2), round(lon, 2)])
                lat = lon = None
            elif paises_chk and cp is None and not self._pais_cerca(lat, lon, paises_chk):
                # en el mar o fuera de todo polígono, lejos del país del texto
                lejos = all(haversine((lat, lon), (self.pais[p]["lat"], self.pais[p]["lon"])) > 2500
                            for p in paises if p in self.pais)
                if lejos:
                    out.update(lat=None, lon=None, como="descartado", antes=[round(lat, 2), round(lon, 2)])
                    lat = lon = None
        # 3. país y estado
        if lat is not None:
            cp = self.pais_en(lat, lon)
            if cp is None and paises:
                cp = paises[0]
            out["pais"] = cp or (paises[0] if paises else None)
            if nivel == "pais":
                out["estado"] = None
            else:
                out["estado"] = self.estado_en(lat, lon, out["pais"]) or (
                    estado if estado in self.estado and self.estado[estado]["p"] == out["pais"] else None)
        else:
            out["pais"] = paises[0] if paises else None
            out["estado"] = estado if estado in self.estado else None
            # sin coordenadas: centro del estado o del país (impreciso)
            if out["estado"]:
                e = self.estado[out["estado"]]
                out.update(lat=e["lat"], lon=e["lon"], nivel="estado" if nivel != "pais" else "pais",
                           aprox=True)
                if nivel == "lugar":
                    out["nivel"] = "estado"
            elif out["pais"] in self.pais:
                p = self.pais[out["pais"]]
                out.update(lat=p["lat"], lon=p["lon"], nivel="pais", aprox=True)
        return out


# ---------------------------------------------------------------- recorte del mapa
def topologia_reducida(ruta, objeto, conservar):
    """Copia de la topología con solo las geometrías aceptadas por conservar(props),
    y solo los arcos que usan."""
    topo = leer_json(ruta)
    geoms = [g for g in topo["objects"][objeto]["geometries"] if conservar(g.get("properties", {}))]
    usados = {}

    def mapear(a):
        if isinstance(a, list):
            return [mapear(x) for x in a]
        i = a if a >= 0 else ~a
        if i not in usados:
            usados[i] = len(usados)
        j = usados[i]
        return j if a >= 0 else ~j

    for g in geoms:
        if "arcs" in g:
            g["arcs"] = mapear(g["arcs"])
    arcos = [None] * len(usados)
    for i, j in usados.items():
        arcos[j] = topo["arcs"][i]
    return {"type": "Topology", "transform": topo.get("transform"), "arcs": arcos,
            "objects": {objeto: {"type": "GeometryCollection", "geometries": geoms}}}
