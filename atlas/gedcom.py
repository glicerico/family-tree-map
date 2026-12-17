"""Lectura de archivos GEDCOM 5.5 / 5.5.1 (FamilySearch, Ancestry, MyHeritage, Gramps…).

Devuelve personas y familias como diccionarios simples. No depende de nada fuera
de la biblioteca estándar.
"""
import codecs
import re
import unicodedata

from .textos import t

MESES = {
    # inglés y abreviaturas GEDCOM
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
    "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9, "oct": 10,
    "october": 10, "nov": 11, "november": 11, "dec": 12, "december": 12,
    # español
    "ene": 1, "enero": 1, "febrero": 2, "marzo": 3, "abr": 4, "abril": 4,
    "mayo": 5, "junio": 6, "julio": 7, "ago": 8, "agosto": 8,
    "septiembre": 9, "setiembre": 9, "octubre": 10, "noviembre": 11,
    "dic": 12, "diciembre": 12,
    # portugués, francés, italiano, alemán (formas que no chocan con las anteriores)
    "janeiro": 1, "fevereiro": 2, "marco": 3, "março": 3, "maio": 5, "junho": 6,
    "julho": 7, "setembro": 9, "outubro": 10, "novembro": 11, "dezembro": 12,
    "janvier": 1, "fevrier": 2, "février": 2, "mars": 3, "avril": 4, "mai": 5,
    "juin": 6, "juillet": 7, "aout": 8, "août": 8, "septembre": 9, "octobre": 10,
    "novembre": 11, "decembre": 12, "décembre": 12,
    "gennaio": 1, "febbraio": 2, "aprile": 4, "maggio": 5, "giugno": 6,
    "luglio": 7, "settembre": 9, "ottobre": 10, "dicembre": 12,
    "januar": 1, "februar": 2, "märz": 3, "maerz": 3, "juni": 6, "juli": 7,
    "oktober": 10, "dezember": 12,
}
APROX = re.compile(r"\b(abt|about|aprox|aproximadamente|circa|ca|c|cal|calculated|est|estimated|"
                   r"bet|between|entre|desde|from|to|and|int|vers|um|ungefähr)\b\.?", re.I)
ANTES = re.compile(r"\b(bef|before|antes|avant|vor)\b", re.I)
DESPUES = re.compile(r"\b(aft|after|despu[eé]s|apr[eè]s|nach)\b", re.I)
TAGS_EVENTO = {"BIRT", "CHR", "BAPM", "DEAT", "BURI", "CREM", "RESI", "IMMI", "EMIG",
               "NATU", "OCCU", "CAST", "NATI", "EVEN", "_MILT", "CENS", "EDUC", "RELI",
               "TITL", "PROB", "CONF", "MARR", "DIV", "_COML", "ANUL", "GRAD", "RETI", "WILL"}


def leer_fecha(texto):
    """'ABT 12 MAR 1750' -> {'anio': 1750, 'mes': 3, 'dia': 12, 'cal': 'aprox'}"""
    if not texto:
        return None
    t = texto.strip()
    t = re.sub(r"@#D[A-Z ]+@", "", t)  # calendario (@#DJULIAN@…)
    anios = [int(y) for y in re.findall(r"(?<!\d)(\d{3,4})(?!\d)", t)]
    anios = [y for y in anios if 1000 <= y <= 2100]
    if not anios:
        return None
    cal = "exacta"
    if ANTES.search(t):
        cal = "antes"
    elif DESPUES.search(t):
        cal = "despues"
    elif APROX.search(t) or len(anios) > 1 or "?" in t:
        cal = "aprox"
    anio = anios[0] if len(anios) == 1 else round(sum(anios[:2]) / 2)
    mes = dia = None
    for w in re.findall(r"[^\W\d_]+", t):
        m = MESES.get(w.lower().rstrip("."))
        if m:
            mes = m
            break
    if mes and len(anios) == 1:
        d = re.match(r"\s*(?:[A-Za-z]+\.?\s+)?(\d{1,2})\b(?!\d)", t)
        if d and int(d.group(1)) <= 31:
            dia = int(d.group(1))
    return {"anio": anio, "mes": mes, "dia": dia, "cal": cal, "texto": t}


# ANSEL (ANSI Z39.47), usado por archivos viejos de Ancestry y Family Tree Maker: los acentos
# son bytes que van ANTES de la letra.
_ANSEL_COMB = dict(zip(range(0xE0, 0xFF), "\u0309\u0300\u0301\u0302\u0303\u0304\u0306\u0307\u0308\u030c\u030a"
                       "\ufe20\ufe21\u0315\u030b\u0310\u0327\u0328\u0323\u0324\u0325\u0333\u0332\u0326\u031c"
                       "\u032e\ufe22\ufe23\u0000\u0000\u0313"))
_ANSEL_LETRA = {0xA1: "Ł", 0xA2: "Ø", 0xA3: "Đ", 0xA4: "Þ", 0xA5: "Æ", 0xA6: "Œ", 0xA7: "ʹ", 0xA8: "·", 0xA9: "♭",
                0xAA: "®", 0xAB: "±", 0xAC: "Ơ", 0xAD: "Ư", 0xAE: "ʼ", 0xB0: "ʻ", 0xB1: "ł", 0xB2: "ø", 0xB3: "đ",
                0xB4: "þ", 0xB5: "æ", 0xB6: "œ", 0xB7: "ʺ", 0xB8: "ı", 0xB9: "£", 0xBA: "ð", 0xBC: "ơ", 0xBD: "ư",
                0xC0: "°", 0xC1: "ℓ", 0xC2: "℗", 0xC3: "©", 0xC4: "♯", 0xC5: "¿", 0xC6: "¡", 0xC7: "ß", 0xC8: "€",
                0xCF: "ß"}


def _ansel(crudo):
    out, pend = [], []
    for b in crudo:
        if b in _ANSEL_COMB and b >= 0xE0:
            if _ANSEL_COMB[b] != "\u0000":
                pend.append(_ANSEL_COMB[b])
            continue
        c = chr(b) if b < 0x80 else _ANSEL_LETRA.get(b, "\ufffd")
        out.append(c + "".join(pend))
        pend = []
    return unicodedata.normalize("NFC", "".join(out))


def _abrir(ruta):
    """Detecta la codificación: BOM UTF-8/16, la etiqueta CHAR o, si falla, cp1252."""
    with open(ruta, "rb") as fh:
        crudo = fh.read()
    if crudo.startswith(codecs.BOM_UTF16_LE) or crudo.startswith(codecs.BOM_UTF16_BE):
        return crudo.decode("utf-16")
    if crudo.startswith(codecs.BOM_UTF8):
        return crudo[3:].decode("utf-8", errors="replace")
    cab = crudo[:4000].decode("ascii", errors="ignore").upper()
    m = re.search(r"\n1 CHAR (\S+)", cab)
    char = m.group(1) if m else "UTF-8"
    if char in ("ANSI", "WINDOWS-1252", "CP1252", "IBMPC", "IBM WINDOWS"):
        return crudo.decode("cp1252", errors="replace")
    if char in ("MACINTOSH", "MACROMAN"):
        return crudo.decode("mac_roman", errors="replace")
    try:
        return crudo.decode("utf-8")
    except UnicodeDecodeError:
        if char == "ANSEL":
            return _ansel(crudo)
        return crudo.decode("cp1252", errors="replace")


def leer_registros(ruta):
    """Agrupa las líneas en registros de nivel 0 con sus hijos anidados."""
    registros, pila = [], []
    for linea in _abrir(ruta).splitlines():
        linea = linea.strip("\ufeff\r\n ")
        if not linea:
            continue
        m = re.match(r"^(\d+)\s+(@[^@]+@\s+)?(\S+)(?:\s(.*))?$", linea)
        if not m:
            continue
        nivel = int(m.group(1))
        nodo = {"tag": m.group(3).upper(), "xref": (m.group(2) or "").strip() or None,
                "valor": m.group(4) or "", "hijos": []}
        if nodo["tag"] in ("CONC", "CONT") and pila:
            padre = pila[nivel - 1] if 0 < nivel <= len(pila) else pila[-1]
            padre["valor"] += ("\n" if nodo["tag"] == "CONT" else "") + nodo["valor"]
            continue
        del pila[nivel:]
        if nivel == 0:
            registros.append(nodo)
        elif pila:
            pila[min(nivel, len(pila)) - 1]["hijos"].append(nodo)
        else:
            continue
        pila.append(nodo)
    return registros


def _hijo(nodo, tag):
    return next((c for c in nodo["hijos"] if c["tag"] == tag), None)


def _hijos(nodo, tag):
    return [c for c in nodo["hijos"] if c["tag"] == tag]


def _coord(txt, pos, neg):
    t = (txt or "").strip().upper()
    if not t:
        return None
    signo = -1 if t[0] == neg or t.startswith("-") else 1
    try:
        return signo * float(t.lstrip(pos + neg + "+-").replace(",", "."))
    except ValueError:
        return None


def _evento(nodo, notas):
    ev = {"tag": nodo["tag"], "valor": nodo["valor"].strip() or None}
    d = _hijo(nodo, "DATE")
    if d:
        ev["fecha"] = leer_fecha(d["valor"])
    p = _hijo(nodo, "PLAC")
    if p:
        ev["lugar"] = re.sub(r"\s+", " ", p["valor"]).strip(" ,") or None
        mp = _hijo(p, "MAP")
        if mp:
            la, lo = _hijo(mp, "LATI"), _hijo(mp, "LONG")
            la = _coord(la and la["valor"], "N", "S")
            lo = _coord(lo and lo["valor"], "E", "W")
            if la is not None and lo is not None and -90 <= la <= 90 and -180 <= lo <= 180 and (la, lo) != (0, 0):
                ev["lat"], ev["lon"] = la, lo
    ty = _hijo(nodo, "TYPE")
    if ty:
        ev["tipo"] = ty["valor"].strip()
    ns = [notas.get(n["valor"].strip(), n["valor"]) for n in _hijos(nodo, "NOTE")]
    if ns:
        ev["notas"] = ns
    ev["fuentes"] = len(_hijos(nodo, "SOUR"))
    return ev


def leer_gedcom(ruta):
    """Devuelve (personas, familias, cabecera)."""
    regs = leer_registros(ruta)
    notas = {r["xref"]: r["valor"] for r in regs if r["tag"] == "NOTE" and r["xref"]}
    cab = {}
    for r in regs:
        if r["tag"] == "HEAD":
            s = _hijo(r, "SOUR")
            if s:
                cab["programa"] = (s["valor"] or "").strip()
                nm = _hijo(s, "NAME")
                if nm:
                    cab["programa_nombre"] = nm["valor"].strip()
    personas, familias = {}, {}
    for r in regs:
        if r["tag"] == "INDI" and r["xref"]:
            nombres = _hijos(r, "NAME")
            completo = (nombres[0]["valor"] if nombres else "").strip()
            m = re.match(r"^(.*?)\s*/(.*?)/\s*(.*)$", completo)
            if m:
                nombre, apellido = m.group(1).strip(), m.group(2).strip()
                sufijo = m.group(3).strip()
            else:
                nombre, apellido, sufijo = completo, "", ""
            if nombres:
                g, s = _hijo(nombres[0], "GIVN"), _hijo(nombres[0], "SURN")
                nombre = nombre or (g["valor"].strip() if g else "")
                apellido = apellido or (s["valor"].strip() if s else "")
            sx = _hijo(r, "SEX")
            fs = _hijo(r, "_FSFTID") or _hijo(r, "_FID")
            p = {
                "id": r["xref"], "nombre": nombre, "apellido": apellido,
                "completo": " ".join(x for x in (nombre, apellido, sufijo) if x).strip() or "?",
                "sexo": (sx["valor"].strip()[:1].upper() if sx else "U") or "U",
                "fsid": fs["valor"].strip() if fs else None,
                "famc": [], "fams": [c["valor"].strip() for c in _hijos(r, "FAMS")],
                "eventos": [], "fuentes": 0, "notas": [], "alias": [],
            }
            for c in _hijos(r, "FAMC"):
                ped = _hijo(c, "PEDI")
                biologico = not ped or ped["valor"].strip().lower() in ("birth", "nacimiento", "")
                (p["famc"].insert(0, c["valor"].strip()) if biologico else p["famc"].append(c["valor"].strip()))
            for n in nombres[1:3]:
                alt = n["valor"].replace("/", "").strip()
                if alt and alt != p["completo"]:
                    p["alias"].append(alt)
            for c in r["hijos"]:
                if c["tag"] in TAGS_EVENTO:
                    ev = _evento(c, notas)
                    if c["tag"] == "EVEN" and (ev.get("tipo") or "").lower() == "aka":
                        if ev.get("valor"):
                            p["alias"].append(ev["valor"])
                        continue
                    p["eventos"].append(ev)
                    p["fuentes"] += ev["fuentes"]
                elif c["tag"] == "SOUR":
                    p["fuentes"] += 1
                elif c["tag"] == "NOTE":
                    p["notas"].append(notas.get(c["valor"].strip(), c["valor"]))
            personas[p["id"]] = p
        elif r["tag"] == "FAM" and r["xref"]:
            h, w = _hijo(r, "HUSB"), _hijo(r, "WIFE")
            familias[r["xref"]] = {
                "id": r["xref"],
                "esposo": h["valor"].strip() if h else None,
                "esposa": w["valor"].strip() if w else None,
                "hijos": [c["valor"].strip() for c in _hijos(r, "CHIL")],
                "eventos": [_evento(c, notas) for c in r["hijos"] if c["tag"] in TAGS_EVENTO],
            }
    # padres de cada persona: primera familia biológica que exista
    for p in personas.values():
        p["padre"] = p["madre"] = None
        for f in p["famc"]:
            fam = familias.get(f)
            if fam:
                p["padre"] = fam["esposo"] if fam["esposo"] in personas else None
                p["madre"] = fam["esposa"] if fam["esposa"] in personas else None
                break
    return personas, familias, cab


def buscar_raiz(personas, criterio=None):
    """Elige la persona raíz: por ID GEDCOM (@I1@), ID de FamilySearch (fs:XXXX-XXX o
    XXXX-XXX) o parte del nombre. Sin criterio, la primera persona del archivo."""
    if not personas:
        raise SystemExit(t("El archivo no tiene personas (INDI).", "The file has no people (INDI)."))
    if not criterio:
        return next(iter(personas))
    c = criterio.strip()
    if c in personas:
        return c
    if "@" + c.strip("@") + "@" in personas:
        return "@" + c.strip("@") + "@"
    fs = c[3:] if c.lower().startswith("fs:") else c
    for k, p in personas.items():
        if p["fsid"] and p["fsid"].upper() == fs.upper():
            return k
    baja = c.lower()
    candidatos = [k for k, p in personas.items() if baja in p["completo"].lower()]
    if len(candidatos) == 1:
        return candidatos[0]
    if candidatos:
        lista = "\n".join(f"  {k}  {personas[k]['completo']}" for k in candidatos[:15])
        raise SystemExit(t(f"Hay {len(candidatos)} personas que coinciden con «{criterio}»; usa su ID con --raiz:\n{lista}",
                           f"{len(candidatos)} people match \"{criterio}\"; use their ID with --raiz:\n{lista}"))
    raise SystemExit(t(f"No encontré a «{criterio}» en el archivo.", f"Could not find \"{criterio}\" in the file."))
