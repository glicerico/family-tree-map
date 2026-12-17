"""Arma un solo archivo HTML autocontenido: plantilla + estilos + código + datos + mapa."""
import json
import os
import re
from collections import Counter

from .geo import RECURSOS, leer_json, topologia_reducida

AQUI = os.path.dirname(__file__)
VERSION = "1.0.0"
# Dirección pública del repositorio, para el enlace al pie de cada atlas (vacía: sin enlace).
REPO_URL = "https://github.com/glicerico/family-tree-map"
HAZ_EL_TUYO = "https://glicerico.github.io/family-tree-map/make/"


def _leer(*partes):
    with open(os.path.join(AQUI, *partes), encoding="utf-8") as fh:
        return fh.read()


def _json_seguro(obj):
    """JSON dentro de <script>: sin '</' ni separadores de línea problemáticos."""
    txt = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return txt.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def mapa_para(personas, hogar):
    """Todos los países y los estados/provincias de los países con más ancestros."""
    paises = leer_json(os.path.join(RECURSOS, "paises.topo.json"))
    c = Counter(p.get("pa") for p in personas if p.get("pa"))
    total = sum(c.values()) or 1
    con_estados = {hogar} | {k for k, n in c.most_common(8) if n / total >= 0.01}
    estados = topologia_reducida(os.path.join(RECURSOS, "estados.topo.json"), "estados",
                                 lambda pr: pr.get("p") in con_estados)
    for g in estados["objects"]["estados"]["geometries"]:
        g["properties"] = {"id": g["properties"].get("id")}
    for g in paises["objects"]["paises"]["geometries"]:
        g["properties"] = {"id": g["properties"].get("id")}
    return {"paises": paises, "estados": estados}


def generar(meta, personas, resumen, ruta_salida):
    meta = dict(meta, version=VERSION, repo=REPO_URL, crear=HAZ_EL_TUYO)
    datos = {"meta": meta, "personas": personas, "resumen": resumen, "mapa": mapa_para(personas, meta.get("hogar"))}
    if any(x.get("t") in ("casta", "calidad", "origen") for p in personas for x in p.get("x", [])):
        todas = leer_json(os.path.join(RECURSOS, "castas.json"))
        datos["castas"] = {k: v[meta["idioma"]] for k, v in todas.items() if not k.startswith("_")}
        datos["castas"]["_aviso"] = todas["_aviso"][meta["idioma"]]
    html = _leer("plantilla", "index.html")
    # textos fijos: [[español|english]]
    i = 0 if meta["idioma"] == "es" else 1
    html = re.sub(r"\[\[(.*?)\|(.*?)\]\]", lambda m: m.group(1 + i), html, flags=re.S)
    titulo = meta.get("titulo") or (("Atlas de la familia " if meta["idioma"] == "es" else "The ")
                                    + (meta.get("familia") or "") + ("" if meta["idioma"] == "es" else " family atlas")).strip()
    reemplazos = {
        "{{IDIOMA}}": meta["idioma"],
        "{{TITULO}}": _escapar(titulo),
        "{{ESTILO}}": _leer("plantilla", "estilo.css"),
        "{{D3}}": _leer("vendor", "d3.min.js"),
        "{{TOPOJSON}}": _leer("vendor", "topojson-client.min.js"),
        "{{DATOS}}": _json_seguro(datos),
        "{{APP}}": _leer("plantilla", "app.js"),
    }
    # una sola pasada: el contenido insertado nunca se vuelve a examinar
    html = re.sub(r"\{\{[A-Z0-9]+\}\}", lambda m: reemplazos.get(m.group(0), m.group(0)), html)
    with open(ruta_salida, "w", encoding="utf-8") as fh:
        fh.write(html)
    return os.path.getsize(ruta_salida)


def _escapar(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
