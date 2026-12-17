"""Del GEDCOM leído al modelo que usa la página: ancestros directos de la raíz,
lugares, regiones, ramas, parejas, migraciones y pistas."""
import datetime
import math
import re
from collections import Counter, defaultdict

from .textos import t
from .geo import haversine, normal

NIVEL = {"lugar": 0, "estado": 1, "pais": 2, None: 3}
CAL = {"exacta": "", "aprox": "~", "antes": "<", "despues": ">"}
TAGS_HECHO = {"CAST": "casta", "NATI": "origen", "OCCU": "oficio", "_MILT": "milicia", "IMMI": "inmigracion",
              "EMIG": "emigracion", "NATU": "naturalizacion", "TITL": "titulo", "RELI": "religion", "EDUC": "estudios"}
TIPOS_CASTA = re.compile(r"casta|calidad|caste|race|raza|ethnic", re.I)
BASURA_LUGAR = re.compile(r"sagrario|parroquia|catedral|iglesia|nuestra senora|church|parish|cemetery|cementerio|"
                          r"panteon|hospital|capilla|chapel|evangelisch|katholisch|santuario|templo", re.I)
COLORES = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef"]
COLOR_OTROS_HOGAR, COLOR_OTROS, COLOR_SL = "#7d93ab", "#d9cfbd", "#3e5670"
COLORES_RAMA = {4: "#338ced", 5: "#00a888", 6: "#e76624", 7: "#ece6d6"}


def _anio(ev):
    return ev["fecha"]["anio"] if ev and ev.get("fecha") else None


def _evento(p, *tags):
    for t in tags:
        for e in p["eventos"]:
            if e["tag"] == t and e.get("fecha"):
                return e
    for t in tags:
        for e in p["eventos"]:
            if e["tag"] == t:
                return e
    return None


def lugar_corto(lugar, mundo):
    if not lugar:
        return ""
    partes = [s.strip() for s in lugar.split(",") if s.strip()]
    limpias = [s for s in partes if not BASURA_LUGAR.search(normal(s))] or partes
    sin_pais = [s for s in limpias if normal(s) not in mundo.nombre_pais] or limpias[:1]
    out = []
    for s in sin_pais:
        if not out or normal(s) not in normal(out[-1]):
            out.append(s)
    return ", ".join(out[:2])


def construir(personas, familias, raiz, mundo, opciones):
    idioma = opciones.get("idioma", "es")
    hoy = datetime.date.today()
    anio_actual = hoy.year

    # ------------------------------------------------------------ ancestros (BFS)
    gen, via = {raiz: 0}, {}
    cola = [raiz]
    for x in cola:
        for par in (personas[x]["padre"], personas[x]["madre"]):
            if par and par not in gen:
                gen[par] = gen[x] + 1
                via[par] = x
                cola.append(par)
    anc = cola  # en orden de generación
    hijos = defaultdict(list)
    for x in anc:
        for par in (personas[x]["padre"], personas[x]["madre"]):
            if par in gen:
                hijos[par].append(x)

    # ------------------------------------------------------------ fechas
    reg = {}
    for x in anc:
        p = personas[x]
        b = _evento(p, "BIRT", "CHR", "BAPM")
        d = _evento(p, "DEAT", "BURI", "CREM")
        reg[x] = {"by": _anio(b), "dy": _anio(d),
                  "bq": CAL.get(b["fecha"]["cal"], "") if b and b.get("fecha") else "",
                  "dq": CAL.get(d["fecha"]["cal"], "") if d and d.get("fecha") else "",
                  "muerte": d is not None}
    # edad típica al tener hijos, del propio árbol
    edades = {"M": [], "F": []}
    for x in anc:
        for par, s in ((personas[x]["padre"], "M"), (personas[x]["madre"], "F")):
            if par in reg and reg[x]["by"] and reg[par]["by"] and reg[x]["bq"] == "" and reg[par]["bq"] == "":
                e = reg[x]["by"] - reg[par]["by"]
                if 14 <= e <= 70:
                    edades[s].append(e)

    def mediana(v, defecto):
        v = sorted(v)
        return v[len(v) // 2] if len(v) >= 8 else defecto

    edad_padre, edad_madre = mediana(edades["M"], 32), mediana(edades["F"], 26)
    for _ in range(8):
        for x in anc:
            r = reg[x]
            if r["by"]:
                continue
            s = personas[x]["sexo"]
            dif = edad_padre if s == "M" else edad_madre if s == "F" else (edad_padre + edad_madre) // 2
            est = [reg[c]["by"] - dif for c in hijos[x] if reg[c]["by"] and reg[c]["bq"] != "e"]
            est = est or [reg[c]["by"] - dif for c in hijos[x] if reg[c]["by"]]
            if not est:
                est = [reg[par]["by"] + (edad_padre + edad_madre) // 2
                       for par in (personas[x]["padre"], personas[x]["madre"]) if par in reg and reg[par]["by"]]
            if not est and r["dy"]:
                est = [r["dy"] - 60]
            if est:
                r["by"], r["bq"] = round(sum(est) / len(est)), "e"

    # ------------------------------------------------------------ lugares
    correcciones = {}
    out, por_id = [], {}
    for x in anc:
        p, r = personas[x], reg[x]
        pts = []

        def punto(e, etiqueta=None):
            if not e.get("lugar") and e.get("lat") is None:
                return
            g = mundo.resolver(e.get("lugar"), e.get("lat"), e.get("lon"))
            if g.get("como") in ("corregido", "descartado") and e.get("lugar") and not (
                    g["lat"] is not None and g.get("antes") and haversine(g["antes"], (g["lat"], g["lon"])) < 60):
                correcciones[e["lugar"]] = {"lugar": e["lugar"], "antes": g.get("antes"),
                                            "ahora": [g["lat"], g["lon"]] if g["lat"] is not None else None,
                                            "como": g.get("nombre") if g["como"] == "corregido" else None}
            if g["lat"] is None and not g["pais"]:
                return
            t = e["tag"]
            pts.append({"y": _anio(e), "t": t, "l": etiqueta or (e.get("tipo") if t == "EVEN" else None),
                        "v": (e.get("valor") or "")[:90], "pl": e.get("lugar") or "",
                        "sp": lugar_corto(e.get("lugar"), mundo),
                        "la": round(g["lat"], 4) if g["lat"] is not None else None,
                        "lo": round(g["lon"], 4) if g["lon"] is not None else None,
                        "pr": g["nivel"], "pa": g["pais"], "es": g["estado"],
                        "ap": bool(g.get("aprox")), "fx": g.get("como") == "corregido"})

        for e in p["eventos"]:
            punto(e)
        for fid in p["fams"]:
            fam = familias.get(fid)
            if fam:
                for e in fam["eventos"]:
                    if e["tag"] == "MARR":
                        punto(e)
        orden = {"BIRT": 0, "CHR": 1, "BAPM": 1}
        cands = [q for q in pts if q["t"] in orden and q["la"] is not None]
        cands.sort(key=lambda q: (q["ap"], NIVEL.get(q["pr"], 3), orden[q["t"]]))
        nac = cands[0] if cands else next((q for q in pts if q["t"] in orden), None)
        muerte = next((q for t in ("DEAT", "BURI", "CREM") for q in pts if q["t"] == t), None)
        rec = {
            "id": x, "n": p["completo"], "gv": p["nombre"], "sn": p["apellido"], "s": p["sexo"],
            "g": gen[x], "via": via.get(x), "f": p["padre"] if p["padre"] in gen else None,
            "m": p["madre"] if p["madre"] in gen else None,
            "by": r["by"], "bq": r["bq"], "dy": r["dy"], "dq": r["dq"],
            "bp": nac["sp"] if nac else "", "bpl": nac["pl"] if nac else "",
            "bla": nac["la"] if nac else None, "blo": nac["lo"] if nac else None,
            "bpr": ("estado" if nac["ap"] and nac["pr"] == "lugar" else nac["pr"]) if nac else None,
            "pa": nac["pa"] if nac else None, "est": nac["es"] if nac else None,
            "dp": muerte["sp"] if muerte else "",
            "pts": sorted([q for q in pts if q["la"] is not None], key=lambda q: (q["y"] or 99999, orden.get(q["t"], 5))),
            "src": p["fuentes"], "fs": p["fsid"],
            "nh": sum(len(familias[f]["hijos"]) for f in p["fams"] if f in familias),
            "x": [], "aka": p["alias"][:3],
        }
        for e in p["eventos"]:
            clave = TAGS_HECHO.get(e["tag"])
            if e["tag"] == "EVEN" and TIPOS_CASTA.search(e.get("tipo") or ""):
                clave = "casta"
            if clave and (e.get("valor") or clave in ("inmigracion", "emigracion")):
                rec["x"].append({"t": clave, "v": (e.get("valor") or "").strip()[:90], "y": _anio(e),
                                 "p": lugar_corto(e.get("lugar"), mundo)})
        notas = sorted(p["notas"], key=len, reverse=True)
        if notas:
            txt = re.sub(r"=+ ?[^=\n]{0,40}? ?=+", "", notas[0])
            txt = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u203C\u2E3B]+", "", txt)
            txt = re.sub(r"\s*\n\s*", "\n", txt).strip()
            if txt:
                rec["nt"] = txt[:900] + ("…" if len(txt) > 900 else "")
                rec["ntn"] = len(p["notas"])
        out.append(rec)
        por_id[x] = rec

    # vida estimada (para la animación) y lugar inferido
    for rec in out:
        x = rec["id"]
        ultimo = max([q["y"] for q in rec["pts"] if q["y"]] + [0])
        hy = [por_id[c]["by"] for c in hijos[x] if por_id[c]["by"]]
        rec["viv"] = (not reg[x]["muerte"]) and (rec["by"] or 0) > anio_actual - 100
        if rec["dy"]:
            rec["de"] = rec["dy"]
        elif rec["by"]:
            rec["de"] = anio_actual if rec["viv"] else min(max(rec["by"] + 62, ultimo, max(hy) if hy else 0), anio_actual)
        else:
            rec["de"] = None
    for rec in out:
        if rec["bla"] is None:
            prim = next((q for q in rec["pts"] if q["la"] is not None), None)
            if prim:
                rec.update(bla=prim["la"], blo=prim["lo"], bpr=prim["pr"], pa=rec["pa"] or prim["pa"],
                           est=rec["est"] or prim["es"], binf="primero")
            else:
                hijo = next((por_id[c] for c in hijos[rec["id"]] if por_id[c]["bla"] is not None), None)
                if hijo:
                    rec.update(bla=hijo["bla"], blo=hijo["blo"], bpr=hijo["bpr"], binf="hijo",
                               pa=rec["pa"] or hijo["pa"], est=rec["est"] or hijo["est"])
                    rec["rgi"] = True

    # ------------------------------------------------------------ regiones
    raiz_rec = por_id[raiz]
    hogar = raiz_rec["pa"]
    if not hogar:
        c = Counter(r["pa"] for r in out if r["g"] <= 3 and r["pa"]) or Counter(r["pa"] for r in out if r["pa"])
        hogar = c.most_common(1)[0][0] if c else None
    grupos = {}
    for nombre, codigos in (opciones.get("regiones") or {}).items():
        for cod in codigos:
            grupos[cod] = nombre

    def unidad(r):
        if r["est"] and r["est"] in grupos:
            return "G:" + grupos[r["est"]]
        if r["pa"] and r["pa"] in grupos:
            return "G:" + grupos[r["pa"]]
        if not r["pa"]:
            return None
        if r["pa"] == hogar and r["est"]:
            return "E:" + r["est"]
        return "P:" + r["pa"]

    unidades = {r["id"]: unidad(r) for r in out}
    cuenta = Counter(u for u in unidades.values() if u and u != "P:" + str(hogar))
    maxr = max(2, min(7, opciones.get("max_regiones", 7)))
    top = [u for u, _ in cuenta.most_common(maxr)]
    hay_otros_hogar = any(u and (u.startswith("E:") or u == "P:" + str(hogar)) and u not in top
                          for u in unidades.values())
    hay_otros = any(u and u.startswith("P:") and u != "P:" + str(hogar) and u not in top for u in unidades.values())

    def nombre_unidad(u):
        tipo, cod = u.split(":", 1)
        return cod if tipo == "G" else mundo.nombre_de_estado(cod) if tipo == "E" else mundo.nombre_de_pais(cod)

    regiones = []
    for i, u in enumerate(top):
        regiones.append({"k": f"r{i}", "n": nombre_unidad(u), "c": COLORES[i], "u": u})
    if hay_otros_hogar:
        regiones.append({"k": "oh", "n": None, "c": COLOR_OTROS_HOGAR})
    if hay_otros:
        regiones.append({"k": "ot", "n": None, "c": COLOR_OTROS})
    regiones.append({"k": "sl", "n": None, "c": COLOR_SL})
    mapa_u = {r["u"]: r["k"] for r in regiones if r.get("u")}
    for rec in out:
        u = unidades[rec["id"]]
        if u is None:
            rec["rg"] = "sl"
        elif u in mapa_u:
            rec["rg"] = mapa_u[u]
        elif u.startswith("E:") or u == "P:" + str(hogar) or (u.startswith("G:") and hay_otros_hogar):
            rec["rg"] = "oh"
        else:
            rec["rg"] = "ot"

    # ------------------------------------------------------------ ramas (cuatro abuelos)
    rama = {raiz: 0}
    padre, madre = personas[raiz]["padre"], personas[raiz]["madre"]
    if padre in gen:
        rama[padre] = 2
    if madre in gen:
        rama[madre] = 3
    for base, (a, b) in ((padre, (4, 5)), (madre, (6, 7))):
        if base in gen:
            if personas[base]["padre"] in gen:
                rama[personas[base]["padre"]] = a
            if personas[base]["madre"] in gen:
                rama[personas[base]["madre"]] = b
    for x in anc:
        if x not in rama:
            rama[x] = rama.get(via.get(x), -1)
    mascara = defaultdict(int)
    for x, k in list(rama.items()):
        if 4 <= k <= 7 and gen[x] == 2:
            pila, vistos = [x], set()
            while pila:
                y = pila.pop()
                if y in vistos:
                    continue
                vistos.add(y)
                mascara[y] |= 1 << (k - 4)
                pila.extend(q for q in (personas[y]["padre"], personas[y]["madre"]) if q in gen)
    ramas = []
    for x, k in rama.items():
        if 4 <= k <= 7 and gen[x] == 2:
            r = por_id[x]
            d = nombre_unidad(unidades[x]) if unidades[x] else ""
            if unidades[x] and unidades[x].startswith("P:") and r["est"]:
                d = mundo.nombre_de_estado(r["est"]) + ", " + d
            ramas.append({"k": k, "id": x, "n": (r["sn"] or r["gv"] or "?").strip(), "d": d, "c": COLORES_RAMA[k]})
    ramas.sort(key=lambda b: b["k"])
    for rec in out:
        rec["br"] = rama.get(rec["id"], -1)
        rec["bm"] = mascara.get(rec["id"], 0)

    # ------------------------------------------------------------ caminos y composición por generación
    caminos, gmax = Counter(), Counter()
    comp = []
    nivel = Counter({raiz: 1})
    g = 0
    while nivel and g <= 60:
        if g >= 1:
            c = Counter()
            for x, n in nivel.items():
                c[por_id[x]["rg"]] += n
            enc = sum(nivel.values())
            c["nf"] = 2 ** g - enc
            comp.append({"g": g, "tot": 2 ** g, "enc": enc, "u": len(nivel),
                         "c": {k: v for k, v in c.items() if v}})
        sig = Counter()
        for x, n in nivel.items():
            caminos[x] += n
            gmax[x] = g
            for par in (personas[x]["padre"], personas[x]["madre"]):
                if par in gen:
                    sig[par] += n
        nivel = sig
        g += 1
    for rec in out:
        rec["k"] = caminos[rec["id"]]
        rec["gx"] = gmax[rec["id"]]
    maxg = max(r["g"] for r in out)

    # mezcla "en papel": cada línea pesa 1/2^g hasta su ancestro más lejano
    memo, en_curso = {}, set()

    def mezcla(x):
        if x in memo:
            return memo[x]
        en_curso.add(x)
        pars = [q for q in (personas[x]["padre"], personas[x]["madre"]) if q in gen and q not in en_curso]
        if not pars:
            res = {por_id[x]["rg"]: 1.0}
        else:
            res = Counter()
            for q in (personas[x]["padre"], personas[x]["madre"]):
                sub = mezcla(q) if (q in gen and q not in en_curso) else {"nf": 1.0}
                for k, v in sub.items():
                    res[k] += v / 2
            res = dict(res)
        en_curso.discard(x)
        memo[x] = res
        return res

    import sys
    sys.setrecursionlimit(max(10000, sys.getrecursionlimit()))
    papel = mezcla(raiz)

    # ------------------------------------------------------------ parejas
    def distancias(x):
        dist, pila = {}, [(x, 0)]
        while pila:
            y, d = pila.pop()
            if y in dist and dist[y] <= d:
                continue
            dist[y] = d
            q = personas.get(y)
            if q:
                for par in (q["padre"], q["madre"]):
                    if par:
                        pila.append((par, d + 1))
        return dist

    parejas, vistas = [], set()
    for rec in out:
        f, m = rec["f"], rec["m"]
        if not f or not m or (f, m) in vistas:
            continue
        vistas.add((f, m))
        da, db = distancias(f), distancias(m)
        rel = None
        comunes = [(da[c] + db[c], da[c], db[c], c) for c in set(da) & set(db)]
        if comunes:
            comunes.sort()
            _, a, b, _ = comunes[0]
            via_c = sorted({c for (_, aa, bb, c) in comunes if aa == a and bb == b})
            rel = {"g": min(a, b) - 1, "r": abs(a - b), "via": via_c[:2]}
            if min(a, b) == 0:  # uno aparece como ancestro del otro: casi siempre un error del árbol
                rel["err"] = 1
            for c in via_c[:2]:
                if c not in por_id:
                    rel.setdefault("vn", []).append(personas[c]["completo"])
        lf, lm = por_id[f], por_id[m]
        km = None
        if lf["bla"] is not None and lm["bla"] is not None and lf["bpr"] == "lugar" and lm["bpr"] == "lugar" \
                and not lf.get("binf") and not lm.get("binf"):
            km = round(haversine((lf["bla"], lf["blo"]), (lm["bla"], lm["blo"])))
        my = mp = None
        for fid in personas[f]["fams"]:
            fam = familias.get(fid)
            if fam and fam["esposa"] == m:
                for e in fam["eventos"]:
                    if e["tag"] == "MARR":
                        my, mp = _anio(e), lugar_corto(e.get("lugar"), mundo)
        parejas.append({"h": f, "w": m, "c": rec["id"], "y": my, "p": mp, "km": km, "rel": rel})

    # ------------------------------------------------------------ pistas
    fundaciones = opciones.get("fundaciones", [])
    pistas = []
    for rec in out:
        for q in rec["pts"]:
            if not q["y"] or not q["pl"]:
                continue
            ciudad = normal(q["pl"].split(",")[0])
            for (nom, pais, fy) in fundaciones:
                if ciudad == nom and q["pa"] == pais and q["y"] < fy:
                    pistas.append({"id": rec["id"], "k": "anacronismo", "t": q["t"], "l": q["sp"], "y": q["y"], "fy": fy})
                    break
        hy = rec["by"] if rec["bq"] not in ("e", "<", ">") else None
        for rol, par in (("padre", rec["f"]), ("madre", rec["m"])):
            if not par or not hy:
                continue
            pr = por_id[par]
            if pr["by"] and pr["bq"] in ("", "~"):
                edad = hy - pr["by"]
                if edad < 14 or (rol == "madre" and edad > 52) or edad > 75:
                    pistas.append({"id": rec["id"], "k": "edad", "t": "edad", "rol": rol, "e": edad, "par": par})
            if pr["dy"] and pr["dq"] == "" and hy > pr["dy"] + (1 if rol == "padre" else 0):
                pistas.append({"id": rec["id"], "k": "edad", "t": "postumo", "rol": rol, "dy": pr["dy"], "par": par})
        if rec["by"] and rec["dy"] and rec["bq"] == "" and rec["dq"] == "" and rec["dy"] - rec["by"] > 105:
            pistas.append({"id": rec["id"], "k": "edad", "t": "longevo", "e": rec["dy"] - rec["by"]})
        if rec["bpr"] == "pais" and not rec.get("binf"):
            pistas.append({"id": rec["id"], "k": "lugar", "l": rec["bpl"]})
        if rec["src"] == 0 and not rec["viv"]:
            pistas.append({"id": rec["id"], "k": "fuentes"})

    # ------------------------------------------------------------ migraciones
    migr, vistos = [], set()
    for rec in out:
        for c in hijos[rec["id"]]:
            h = por_id[c]
            if rec["pa"] and h["pa"] and not rec.get("rgi") and not h.get("rgi"):
                if rec["pa"] != h["pa"]:
                    clave = (rec["id"], rec["pa"], h["pa"])
                    if clave not in vistos:
                        vistos.add(clave)
                        migr.append({"id": rec["id"], "h": c, "de": rec["pa"], "a": h["pa"], "y": h["by"]})
                elif rec["est"] and h["est"] and rec["est"] != h["est"] and rec["pa"] == hogar:
                    clave = (rec["id"], rec["est"], h["est"])
                    if clave not in vistos:
                        vistos.add(clave)
                        migr.append({"id": rec["id"], "h": c, "de": rec["est"], "a": h["est"], "y": h["by"], "i": 1})

    # ------------------------------------------------------------ privacidad de personas vivas
    if opciones.get("vivos", "ocultar") == "ocultar":
        for rec in out:
            if rec["viv"]:
                e = rec["est"]
                cen = mundo.estado.get(e) if e else None
                rec.update(n=None, gv=None, sn=None, aka=[], x=[], pts=[], nt=None, fs=None, dp="",
                           bp=mundo.nombre_de_estado(e) if e else (mundo.nombre_de_pais(rec["pa"]) if rec["pa"] else ""),
                           bpl="", by=(rec["by"] // 10 * 10) if rec["by"] else None, bq="d", dy=None)
                if cen:
                    rec.update(bla=cen["lat"], blo=cen["lon"], bpr="estado")
                else:
                    rec.update(bla=None, blo=None, bpr=None)
        for pj in parejas:
            if por_id[pj["h"]]["viv"] or por_id[pj["w"]]["viv"]:
                pj.update(y=None, p="", km=None)
        for mg in migr:
            if por_id[mg["h"]]["viv"]:
                mg["y"] = por_id[mg["h"]]["by"]
                mg["d"] = 1
        pistas = [q for q in pistas if not por_id[q["id"]]["viv"]]

    # ------------------------------------------------------------ vistas, etiquetas, destacados
    def caja(pts, lo=0.02, hi=0.98, minw=6.0, minh=4.0, pad=0.08):
        if len(pts) < 3:
            return None
        xs = sorted(p[1] for p in pts)
        ys = sorted(p[0] for p in pts)
        i0, i1 = int(lo * (len(xs) - 1)), int(math.ceil(hi * (len(xs) - 1)))
        x0, x1, y0, y1 = xs[i0], xs[i1], ys[i0], ys[i1]
        w, h = max(x1 - x0, minw), max(y1 - y0, minh)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        w, h = w * (1 + 2 * pad), h * (1 + 2 * pad)
        return [round(cx - w / 2, 2), round(max(-75, cy - h / 2), 2), round(cx + w / 2, 2), round(min(80, cy + h / 2), 2)]

    puntos = [(r["bla"], r["blo"], r) for r in out if r["bla"] is not None and r["bpr"] in ("lugar", "estado")]
    vistas = []
    unidad_raiz = unidades.get(raiz)
    if not (unidad_raiz and unidad_raiz.startswith("E:")):
        cand = [u for u, _ in cuenta.most_common() if u.startswith("E:")]
        unidad_raiz = cand[0] if cand else None
    if unidad_raiz and unidad_raiz.startswith("E:"):
        b = caja([p for p in puntos if unidades[p[2]["id"]] == unidad_raiz], .05, .95, 2.5, 2.0)
        if b:
            vistas.append({"id": "hogar", "n": nombre_unidad(unidad_raiz), "b": b})
    if hogar:
        b = caja([p for p in puntos if p[2]["pa"] == hogar], .03, .97, 5, 4)
        if b:
            vistas.append({"id": "pais", "n": mundo.nombre_de_pais(hogar), "b": b})
    b = caja(puntos, .01, .99, 8, 6)
    if b:
        vistas.append({"id": "todo", "n": None, "b": b})

    def parecidas(a, b):
        ix = max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
        ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - ix
        return ua and ix / ua > 0.55

    unicas = []
    for v in vistas:
        if not any(parecidas(v["b"], u["b"]) for u in unicas):
            unicas.append(v)
    vistas = unicas

    etiquetas = Counter()
    nombre_lugar = {}
    for r in out:
        if r["bla"] is not None and r["bpr"] == "lugar" and not r.get("binf") and r["bp"]:
            clave = (round(r["bla"], 2), round(r["blo"], 2))
            etiquetas[clave] += 1
            nombre_lugar.setdefault(clave, Counter())[r["bp"].split(",")[0].strip()] += 1
    etq = []
    for k, n in etiquetas.most_common(400):
        nom = nombre_lugar[k].most_common(1)[0][0]
        igual = next((e for e in etq if e[0] == nom and abs(e[1] - k[0]) < .3 and abs(e[2] - k[1]) < .3), None)
        if igual:
            igual[3] += n
        elif len(etq) < 220:
            etq.append([nom, k[0], k[1], n])
    etq.sort(key=lambda e: -e[3])

    destacados = []
    for criterio, nota in opciones.get("destacados", []):
        c = criterio.strip()
        cand = [r for r in out if r["id"] == c or r["id"] == "@" + c.strip("@") + "@"
                or (r["fs"] and r["fs"].upper() == c.upper().replace("FS:", ""))]
        if not cand:
            cand = sorted([r for r in out if r["n"] and normal(c) in normal(r["n"])], key=lambda r: r["g"])
        if cand:
            destacados.append({"id": cand[0]["id"], "nota": nota})
        else:
            print(t(f"  aviso: no encontré a «{criterio}» entre los ancestros (destacados)", f"  warning: \"{criterio}\" is not among the ancestors (featured people)"))

    # ------------------------------------------------------------ sucesos históricos
    eventos_todos = opciones.get("eventos", {})
    paises_cuenta = Counter(r["pa"] for r in out if r["pa"])
    total_pa = sum(paises_cuenta.values()) or 1
    elegidos = [hogar] + [p for p, n in paises_cuenta.most_common() if n / total_pa >= 0.03 and p != hogar]
    miny = min((r["by"] for r in out if r["by"] and r["bq"] in ("", "~")), default=1700)
    sucesos = []
    for orden_p, p in enumerate(["*"] + elegidos):
        for y, es, en in eventos_todos.get(p, []):
            if y >= miny - 10 and not any(s[0] == y and s[1] == (es if idioma == "es" else en) for s in sucesos):
                sucesos.append([y, es if idioma == "es" else en, p, orden_p])
    sucesos.sort(key=lambda s: (s[3] if s[2] != "*" else 1, s[0]))
    sucesos = sorted(sucesos[:26], key=lambda s: s[0])

    # nombres de países y estados que aparecen
    nombres = {}
    for r in out:
        for cod in (r["pa"], r["est"]):
            if cod and cod not in nombres:
                nombres[cod] = mundo.nombre_de_estado(cod) if "-" in cod else mundo.nombre_de_pais(cod)
    for m in migr:
        for cod in (m["de"], m["a"]):
            nombres.setdefault(cod, mundo.nombre_de_estado(cod) if "-" in cod else mundo.nombre_de_pais(cod))

    for rec in out:
        if not rec.get("rgi"):
            rec.pop("rgi", None)
        for k in ("aka", "x"):
            if not rec[k]:
                del rec[k]
        for k in ("nt", "binf", "dp", "dq", "dy", "fs", "bpl"):
            if rec.get(k) in (None, ""):
                rec.pop(k, None)
        for q in rec.get("pts", []):
            for k in ("l", "v", "ap", "fx", "es"):
                if not q.get(k):
                    q.pop(k, None)

    meta = {
        "idioma": idioma, "raiz": raiz, "generado": hoy.isoformat(), "hogar": hogar,
        "hogar_n": mundo.nombre_de_pais(hogar) if hogar else None,
        "titulo": opciones.get("titulo"), "subtitulo": opciones.get("subtitulo"),
        "familia": opciones.get("familia") or (personas[raiz]["apellido"] or "").strip(),
        "programa": opciones.get("programa"), "vivos": opciones.get("vivos", "ocultar"),
        "edad_padre": edad_padre, "edad_madre": edad_madre, "anio": anio_actual,
        "ramas": ramas, "regiones": [{k: v for k, v in r.items() if k != "u"} for r in regiones],
        "vistas": vistas, "etiquetas": etq, "sucesos": [s[:3] for s in sucesos], "nombres": nombres,
        "destacados": destacados, "fs": any(r.get("fs") for r in out),
    }
    resumen = {
        "maxg": maxg, "n": len(out),
        "minby": miny, "comp": comp, "papel": {k: round(v, 6) for k, v in papel.items() if v > 1e-7},
        "parejas": parejas, "pistas": pistas, "migr": migr,
        "correcciones": list(correcciones.values()),
    }
    return meta, out, resumen
