"""Puente para la versión en el navegador (docs/make/).

worker.js carga este paquete en Pyodide y llama estas funciones. Cada una devuelve texto JSON:
{"ok": true, ...} o {"ok": false, "error": "código", "detalle": "..."}; la página traduce los códigos
a mensajes claros. Nada sale del navegador: el archivo vive en la memoria de Pyodide.
"""
import contextlib
import csv
import functools
import io
import json
import os
import zipfile

from . import gedcom, geo, modelo, pagina, ubicar

ENTRADA = "/tmp/entrada"
ARBOL = "/tmp/arbol.ged"
SALIDA = "/tmp/atlas.html"
EJEMPLO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ejemplos", "familia_ficticia.ged")

E = {"personas": None, "familias": None, "cab": None, "mundos": {}, "lugares": {}, "contexto": None, "raiz": None}


class ErrorWeb(Exception):
    def __init__(self, codigo, detalle=""):
        super().__init__(codigo)
        self.codigo, self.detalle = codigo, detalle


def _api(fn):
    @functools.wraps(fn)
    def envoltura(*args):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                res = fn(*args)
            return json.dumps(dict(res or {}, ok=True), ensure_ascii=False)
        except ErrorWeb as e:
            return json.dumps({"ok": False, "error": e.codigo, "detalle": e.detalle}, ensure_ascii=False)
        except SystemExit as e:
            return json.dumps({"ok": False, "error": "raiz", "detalle": str(e.code or e)}, ensure_ascii=False)
        except Exception as e:  # noqa: BLE001 — la página muestra un mensaje genérico con el detalle
            return json.dumps({"ok": False, "error": "interno", "detalle": f"{type(e).__name__}: {e}"}, ensure_ascii=False)
    return envoltura


def _mundo(idioma="es"):
    if idioma not in E["mundos"]:
        m = geo.Mundo(idioma)
        for f in E["lugares"].values():
            if f.get("lat") not in (None, ""):
                m.agregar_lugar(f["lugar"], f["lat"], f["lon"], f.get("nombre"))
        E["mundos"][idioma] = m
    return E["mundos"][idioma]


def _persona(pid):
    p = E["personas"][pid]
    nac = next((e for e in p["eventos"] if e["tag"] in ("BIRT", "CHR", "BAPM")), None)
    return {"id": pid, "nombre": p["completo"], "fs": p.get("fsid"),
            "anio": (nac.get("fecha") or {}).get("anio") if nac else None,
            "lugar": (nac.get("lugar") or "") if nac else "",
            "padres": bool(p["padre"] or p["madre"])}


def _ancestros(raiz):
    gen, cola = {raiz: 0}, [raiz]
    for x in cola:
        for par in (E["personas"][x]["padre"], E["personas"][x]["madre"]):
            if par and par not in gen:
                gen[par] = gen[x] + 1
                cola.append(par)
    return cola


def _opciones(idioma="es", **extra):
    fundaciones = []
    with open(os.path.join(geo.RECURSOS, "fundaciones.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(l for l in fh if not l.startswith("#")):
            fundaciones.append((r["ciudad"], r["pais"], int(r["anio"])))
    cab = E["cab"] or {}
    o = {"idioma": idioma, "titulo": None, "subtitulo": None, "familia": None, "vivos": "ocultar", "max_regiones": 7,
         "regiones": None, "destacados": [], "fundaciones": fundaciones,
         "eventos": geo.leer_json(os.path.join(geo.RECURSOS, "eventos.json")),
         "programa": cab.get("programa_nombre") or cab.get("programa")}
    o.update({k: v for k, v in extra.items() if v not in (None, "")})
    return o


@_api
def cargar(nombre="", ejemplo=False):
    """Lee el archivo que la página dejó en /tmp/entrada (o el de la familia ficticia)."""
    if ejemplo:
        ruta = EJEMPLO
    else:
        with open(ENTRADA, "rb") as fh:
            crudo = fh.read()
        if crudo[:4] == b"PK\x03\x04":
            with zipfile.ZipFile(io.BytesIO(crudo)) as z:
                geds = [n for n in z.namelist() if n.lower().endswith((".ged", ".gedcom")) and not n.startswith("__MACOSX")]
                if not geds:
                    raise ErrorWeb("zip_sin_ged", ", ".join(z.namelist()[:5]))
                crudo = z.read(max(geds, key=lambda n: z.getinfo(n).file_size))
        cabeza = crudo[:400].replace(b"\x00", b"").lstrip(b"\xef\xbb\xbf\xff\xfe \r\n\t")
        if not cabeza.startswith(b"0 HEAD") and b"0 HEAD" not in cabeza[:40]:
            raise ErrorWeb("no_gedcom", nombre.rsplit(".", 1)[-1].lower() if "." in nombre else "")
        with open(ARBOL, "wb") as fh:
            fh.write(crudo)
        ruta = ARBOL
    personas, familias, cab = gedcom.leer_gedcom(ruta)
    if not personas:
        raise ErrorWeb("vacio")
    raiz = gedcom.buscar_raiz(personas, None)
    E.update(personas=personas, familias=familias, cab=cab, contexto=None, raiz=raiz)
    return {"personas": len(personas), "familias": len(familias), "programa": cab.get("programa_nombre") or cab.get("programa"),
            "raiz": _persona(raiz)}


@_api
def buscar_personas(texto):
    q = geo.normal(texto)
    palabras = q.split()
    if not palabras:
        return {"lista": []}
    hits = [k for k, p in E["personas"].items() if all(w in geo.normal(p["completo"]) for w in palabras)]
    hits.sort(key=lambda k: (not (E["personas"][k]["padre"] or E["personas"][k]["madre"]), E["personas"][k]["completo"]))
    return {"lista": [_persona(k) for k in hits[:30]], "total": len(hits)}


@_api
def analizar(raiz, idioma="es"):
    E["raiz"] = raiz
    mundo = _mundo(idioma)
    meta, out, res = modelo.construir(E["personas"], E["familias"], raiz, mundo, _opciones(idioma))
    anc = [p for p in out if p["g"] >= 1]
    precisos = sum(1 for p in anc if p.get("bpr") == "lugar")
    pend = ubicar.pendientes(E["personas"], _ancestros(raiz), mundo)
    pend = [(l, n) for l, n in pend if l not in E["lugares"]]
    mas = max((p for p in anc if p.get("n")), key=lambda p: p["k"], default=None)
    return {"ancestros": len(anc), "generaciones": res["maxg"], "anio": res["minby"],
            "precisos": precisos, "paises": [mundo.nombre_de_pais(c) for c, _ in
                                             sorted(((c, sum(1 for p in anc if p.get("pa") == c)) for c in {p.get("pa") for p in anc if p.get("pa")}),
                                                    key=lambda x: -x[1])],
            "familia": meta.get("familia") or "", "pendientes": len(pend), "pendientes_ancestros": sum(n for _, n in pend),
            "mas_caminos": {"nombre": mas["n"], "caminos": mas["k"]} if mas and mas["k"] > 1 else None,
            "raiz": _persona(raiz)}


@_api
def plan_lugares():
    mundo = _mundo("es")
    ids = _ancestros(E["raiz"])
    E["contexto"] = ubicar.Contexto(E["personas"], ids, mundo)
    pend = [l for l, _ in ubicar.pendientes(E["personas"], ids, mundo) if l not in E["lugares"]]
    return {"lugares": pend}


@_api
def consultas(lugar):
    mundo = _mundo("es")
    return {"consultas": ubicar.consultas(lugar, mundo),
            "cerca": E["contexto"].cerca(lugar) if E["contexto"] else None}


@_api
def evaluar(lugar, resultados, cerca):
    r = ubicar.evaluar(json.loads(resultados), lugar, _mundo("es"), json.loads(cerca) if cerca else None)
    return {"estado": r[0], "punto": r[1]} if r else {"estado": None}


@_api
def registrar(lugar, lat=None, lon=None, nombre=""):
    """Guarda el resultado de un lugar: con coordenadas, o sin resultado (lat vacía)."""
    fila = {"lugar": lugar, "lat": lat if lat is not None else "", "lon": lon if lon is not None else "",
            "nombre": nombre or "", "fuente": "osm" if lat is not None else "sin-resultado"}
    E["lugares"][lugar] = fila
    if lat is not None:
        for m in E["mundos"].values():
            m.agregar_lugar(lugar, lat, lon, nombre)
        if E["contexto"]:
            E["contexto"].agregar(lugar, lat, lon)
    return {}


@_api
def precargar(filas):
    """Lugares ya buscados en una visita anterior (guardados en este navegador)."""
    n = 0
    for f in json.loads(filas):
        if f.get("lugar") and f["lugar"] not in E["lugares"]:
            E["lugares"][f["lugar"]] = f
            if f.get("lat") not in (None, ""):
                for m in E["mundos"].values():
                    m.agregar_lugar(f["lugar"], f["lat"], f["lon"], f.get("nombre"))
                n += 1
    return {"cargados": n}


@_api
def lugares_csv():
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=ubicar.CAMPOS)
    w.writeheader()
    for f in E["lugares"].values():
        w.writerow({k: f.get(k, "") for k in ubicar.CAMPOS})
    return {"csv": buf.getvalue(), "filas": list(E["lugares"].values())}


@_api
def construir(opciones):
    o = json.loads(opciones)
    idioma = "en" if o.get("idioma") == "en" else "es"
    raiz = o.get("raiz") or E["raiz"]
    ops = _opciones(idioma, titulo=o.get("titulo"), subtitulo=o.get("subtitulo"), familia=o.get("familia"),
                    vivos="mostrar" if o.get("vivos") == "mostrar" else "ocultar")
    meta, out, res = modelo.construir(E["personas"], E["familias"], raiz, _mundo(idioma), ops)
    tam = pagina.generar(meta, out, res, SALIDA)
    return {"bytes": tam, "familia": meta.get("familia") or "", "ancestros": len(out) - 1}
