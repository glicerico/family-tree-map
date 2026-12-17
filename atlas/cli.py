"""Línea de comandos de Family Tree Map."""
import argparse
import csv
import json
import os
import sys
import time
from collections import Counter

from . import gedcom, geo, modelo, pagina, ubicar
from .textos import IDIOMA, t

RAIZ_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _cargar(args):
    print(t(f"Leyendo {args.gedcom}…", f"Reading {args.gedcom}…"))
    personas, familias, cab = gedcom.leer_gedcom(args.gedcom)
    raiz = gedcom.buscar_raiz(personas, getattr(args, "raiz", None))
    print(t(f"  {len(personas):,} personas, {len(familias):,} familias. Raíz: {personas[raiz]['completo']} ({raiz})",
            f"  {len(personas):,} people, {len(familias):,} families. Root: {personas[raiz]['completo']} ({raiz})"))
    return personas, familias, cab, raiz


def _destacados(ruta):
    out = []
    if not ruta:
        return out
    with open(ruta, encoding="utf-8") as fh:
        for linea in fh:
            linea = linea.strip()
            if not linea or linea.startswith("#"):
                continue
            criterio, _, nota = linea.partition("|")
            out.append((criterio.strip(), nota.strip()))
    return out


def cmd_construir(args):
    t0 = time.time()
    personas, familias, cab, raiz = _cargar(args)
    lugares = _ruta_lugares(args)
    if os.path.exists(lugares):
        print(t(f"  Usando coordenadas de {lugares}", f"  Using coordinates from {lugares}"))
    mundo = geo.Mundo(args.idioma, lugares)
    fundaciones = []
    with open(os.path.join(geo.RECURSOS, "fundaciones.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(l for l in fh if not l.startswith("#")):
            fundaciones.append((r["ciudad"], r["pais"], int(r["anio"])))
    opciones = {
        "idioma": args.idioma, "titulo": args.titulo, "subtitulo": args.subtitulo, "familia": args.familia,
        "vivos": args.vivos, "max_regiones": args.max_regiones,
        "regiones": geo.leer_json(args.regiones).get("grupos", {}) if args.regiones else None,
        "destacados": _destacados(args.destacados), "fundaciones": fundaciones,
        "eventos": geo.leer_json(os.path.join(geo.RECURSOS, "eventos.json")),
        "programa": cab.get("programa_nombre") or cab.get("programa"),
    }
    print(t("Ubicando lugares y calculando el árbol…", "Placing towns and walking the tree…"))
    meta, personas_out, resumen = modelo.construir(personas, familias, raiz, mundo, opciones)
    if getattr(args, "cta", False):  # solo las demos publicadas: botón «Haz el de tu familia»
        meta["cta"] = True
    if args.json:
        os.makedirs(args.json, exist_ok=True)
        for nombre, obj in (("meta", meta), ("personas", personas_out), ("resumen", resumen)):
            with open(os.path.join(args.json, nombre + ".json"), "w", encoding="utf-8") as fh:
                json.dump(obj, fh, ensure_ascii=False, indent=1)
    tam = pagina.generar(meta, personas_out, resumen, args.salida)
    con_lugar = sum(1 for p in personas_out if p.get("bla") is not None)
    print(t(f"\n  {len(personas_out):,} ancestros directos en {resumen['maxg']} generaciones; {con_lugar:,} con lugar en el mapa.",
            f"\n  {len(personas_out):,} direct ancestors over {resumen['maxg']} generations; {con_lugar:,} placed on the map."))
    print(t("  Regiones: ", "  Regions: ") + ", ".join(r["n"] or r["k"] for r in meta["regiones"] if r["n"]))
    if resumen["correcciones"]:
        print(t(f"  {len(resumen['correcciones'])} lugares con coordenadas corregidas o descartadas.",
                f"  {len(resumen['correcciones'])} places had their coordinates corrected or discarded."))
    sin = sum(1 for p in personas_out if p.get("bla") is None)
    if sin > len(personas_out) * 0.3:
        print(t(f"  Aviso: {sin} ancestros no tienen lugar ubicable.", f"  Warning: {sin} ancestors have no place that can be mapped."))
    vagos = sum(1 for p in personas_out if p.get("bla") is not None and p.get("bpr") != "lugar")
    if vagos > len(personas_out) * 0.4:
        print(t(f"  Aviso: {vagos} ancestros solo tienen estado o país (se dibujan como círculos, sin líneas).\n"
                f"  Tu archivo no trae coordenadas: ubícalos con `python3 atlas.py ubicar {args.gedcom}`.",
                f"  Warning: {vagos} ancestors only have a state or country (drawn as circles, without lines).\n"
                f"  Your file has no coordinates: place them with `python3 atlas.py geocode {args.gedcom}`."))
    if args.vivos == "mostrar":
        print(t("  Aviso: --vivos mostrar incluye nombres y fechas de personas vivas. No la publiques sin su permiso.",
                "  Warning: --vivos mostrar includes names and dates of living people. Don't publish it without their consent."))
    print(t(f"\nListo en {time.time() - t0:.0f} s: {args.salida} ({tam / 1e6:.1f} MB). Ábrelo con tu navegador.",
            f"\nDone in {time.time() - t0:.0f} s: {args.salida} ({tam / 1e6:.1f} MB). Open it in your browser."))


def _opciones_basicas(args, cab):
    fundaciones = []
    with open(os.path.join(geo.RECURSOS, "fundaciones.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(l for l in fh if not l.startswith("#")):
            fundaciones.append((r["ciudad"], r["pais"], int(r["anio"])))
    return {"idioma": "es", "titulo": None, "subtitulo": None, "familia": None, "vivos": "ocultar",
            "max_regiones": 7, "regiones": None, "destacados": [], "fundaciones": fundaciones,
            "eventos": geo.leer_json(os.path.join(geo.RECURSOS, "eventos.json")),
            "programa": cab.get("programa_nombre") or cab.get("programa")}


def cmd_revisar(args):
    """Diagnóstico en JSON, pensado para que un agente decida el siguiente paso."""
    import contextlib
    import io
    informe = {"ok": True, "archivo": args.gedcom, "avisos": [], "siguiente": []}
    aviso = lambda codigo, texto, grave=False: (informe["avisos"].append({"codigo": codigo, "texto": texto, "grave": grave}),
                                                grave and informe.__setitem__("ok", False))
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            personas, familias, cab = gedcom.leer_gedcom(args.gedcom)
    except (OSError, UnicodeError, ValueError) as e:
        aviso("no_se_pudo_leer", t(f"No se pudo leer el archivo: {e}", f"Could not read the file: {e}"), True)
        print(json.dumps(informe, ensure_ascii=False, indent=1))
        sys.exit(2)
    informe.update(personas=len(personas), familias=len(familias), programa=cab.get("programa_nombre") or cab.get("programa"))
    if not personas:
        aviso("vacio", t("El archivo no tiene personas: ¿es un GEDCOM?", "The file has no people: is it a GEDCOM?"), True)
        print(json.dumps(informe, ensure_ascii=False, indent=1))
        sys.exit(2)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            raiz = gedcom.buscar_raiz(personas, args.raiz)
    except SystemExit as e:
        aviso("raiz", str(e.code or e), True)
        informe["siguiente"].append(t("python3 atlas.py personas ARCHIVO --buscar NOMBRE  (y luego --raiz con el ID)",
                                      "python3 atlas.py people FILE --buscar NAME  (then --raiz with the ID)"))
        print(json.dumps(informe, ensure_ascii=False, indent=1))
        sys.exit(2)
    r = personas[raiz]
    informe["raiz"] = {"id": raiz, "fs": r["fsid"], "nombre": r["completo"], "con_padres": bool(r["padre"] or r["madre"])}
    mundo = geo.Mundo("es", _ruta_lugares(args))
    with contextlib.redirect_stdout(io.StringIO()):
        meta, out, res = modelo.construir(personas, familias, raiz, mundo, _opciones_basicas(args, cab))
    anc = [p for p in out if p["g"] >= 1]
    con = sum(1 for p in anc if p.get("bla") is not None)
    precisos = sum(1 for p in anc if p.get("bpr") == "lugar")
    informe.update(
        ancestros=len(anc), generaciones=res["maxg"], anio_mas_antiguo=res["minby"],
        con_lugar=con, con_lugar_preciso=precisos, vivos_ocultos=sum(1 for p in out if p.get("viv")),
        paises=sorted({p["pa"] for p in anc if p.get("pa")}), hogar=meta.get("hogar_n"),
        regiones=[x["n"] for x in meta["regiones"] if x.get("n")], ramas=[x["n"] for x in meta["ramas"]],
        correcciones=len(res["correcciones"]), migraciones=len([m for m in res["migr"] if not m.get("i")]),
        ancestro_con_mas_caminos=max(({"nombre": p["n"], "caminos": p["k"]} for p in anc if p.get("n")),
                                     key=lambda x: x["caminos"], default=None))
    if not r["padre"] and not r["madre"]:
        aviso("raiz_sin_padres", t(f"La raíz elegida ({r['completo']}) no tiene padres en el archivo. "
                                   "Probablemente no es la persona correcta: usa el comando personas y elige otra con --raiz.",
                                   f"The chosen root ({r['completo']}) has no parents in the file. "
                                   "It is probably the wrong person: use the people command and pick another with --raiz."), True)
    elif len(anc) < 15:
        aviso("pocos_ancestros", t(f"Solo {len(anc)} ancestros: el atlas lucirá vacío. Baja más generaciones.",
                                   f"Only {len(anc)} ancestors: the atlas will look empty. Download more generations."))
    if anc and con < .5 * len(anc):
        aviso("pocos_lugares", t(f"Solo {con} de {len(anc)} ancestros tienen un lugar ubicable.",
                                 f"Only {con} of {len(anc)} ancestors have a place that can be mapped."))
        informe["siguiente"].append(t(f"python3 atlas.py ubicar {args.gedcom} --si  (consulta OpenStreetMap; pide permiso antes)",
                                      f"python3 atlas.py geocode {args.gedcom} --si  (queries OpenStreetMap; ask permission first)"))
    elif anc and precisos < .6 * len(anc):
        aviso("lugares_vagos", t(f"Solo {precisos} de {len(anc)} ancestros tienen un lugar con coordenadas precisas; "
                                 "los demás se dibujan como círculos sin líneas. El archivo no trae coordenadas: hay que ubicarlos.",
                                 f"Only {precisos} of {len(anc)} ancestors have a place with precise coordinates; "
                                 "the rest are drawn as circles without lines. The file has no coordinates: they need geocoding."))
        informe["siguiente"].append(t(f"python3 atlas.py ubicar {args.gedcom} --si  (consulta OpenStreetMap; "
                                      "pide permiso antes: solo se envían los nombres de los lugares)",
                                      f"python3 atlas.py geocode {args.gedcom} --si  (queries OpenStreetMap; "
                                      "ask permission first: only place names are sent)"))
    if res["maxg"] >= 5:
        sin_padres = sum(1 for p in anc if not p.get("f") and not p.get("m"))
        if sin_padres and r["fsid"]:
            informe["siguiente"].append(t("Para bajar más generaciones (lo corre la persona en su terminal): "
                                          "python3 descargar/familysearch.py --ampliar 6",
                                          "To download more generations (the person runs it in their own terminal): "
                                          "python3 descargar/familysearch.py --ampliar 6"))
    informe["siguiente"].append(f"python3 atlas.py construir {args.gedcom}" + (f" --raiz {args.raiz}" if args.raiz else "")
                                + " -o mis_datos/atlas.html")
    print(json.dumps(informe, ensure_ascii=False, indent=1))
    sys.exit(0 if informe["ok"] else 1)


def cmd_personas(args):
    personas, _, _, _ = _cargar(args)
    q = (args.buscar or "").lower()
    filas = [(k, p) for k, p in personas.items() if q in p["completo"].lower()]
    for k, p in filas[:args.max]:
        b = next((e for e in p["eventos"] if e["tag"] in ("BIRT", "CHR", "BAPM") and e.get("fecha")), None)
        print(f"{k:>10}  {p['fsid'] or '':>9}  {b['fecha']['anio'] if b else '    '}  {p['completo']}")
    if len(filas) > args.max:
        print(t(f"… y {len(filas) - args.max} más (usa --buscar)", f"… and {len(filas) - args.max} more (use --buscar)"))


def cmd_frontera(args):
    personas, _, _, raiz = _cargar(args)
    gen, cola = {raiz: 0}, [raiz]
    for x in cola:
        for par in (personas[x]["padre"], personas[x]["madre"]):
            if par and par not in gen:
                gen[par] = gen[x] + 1
                cola.append(par)
    ids = [personas[x]["fsid"] for x in cola if personas[x]["fsid"]
           and not personas[x]["padre"] and not personas[x]["madre"] and gen[x] >= args.desde]
    if not ids:
        print(t("No hay ancestros sin padres con ID de FamilySearch.", "No parentless ancestors with a FamilySearch ID."), file=sys.stderr)
    salida = open(args.salida, "w") if args.salida else sys.stdout
    for i in ids:
        print(i, file=salida)
    if args.salida:
        salida.close()
        print(t(f"{len(ids)} IDs escritos en {args.salida}", f"{len(ids)} IDs written to {args.salida}"), file=sys.stderr)


def _ancestros(personas, raiz):
    gen, cola = {raiz: 0}, [raiz]
    for x in cola:
        for par in (personas[x]["padre"], personas[x]["madre"]):
            if par and par not in gen:
                gen[par] = gen[x] + 1
                cola.append(par)
    return cola


def _ruta_lugares(args):
    """--lugares explícito, o lugares.csv junto al GEDCOM si existe (o se va a crear)."""
    if getattr(args, "lugares", None):
        return args.lugares
    return os.path.join(os.path.dirname(os.path.abspath(args.gedcom)), "lugares.csv")


def cmd_lugares(args):
    personas, _, _, raiz = _cargar(args)
    ruta = args.salida or _ruta_lugares(args)
    mundo = geo.Mundo("es", ruta)
    filas = ubicar.leer_csv(ruta)
    faltan = ubicar.pendientes(personas, _ancestros(personas, raiz), mundo)
    nuevos = [(l, n) for l, n in faltan if l not in filas]
    if not faltan:
        print(t("Todos los lugares de tus ancestros tienen coordenadas precisas. Nada que hacer.", "All your ancestors' places have precise coordinates. Nothing to do."))
        return
    for lugar, _ in nuevos:
        filas[lugar] = {"lugar": lugar, "lat": "", "lon": "", "nombre": "", "fuente": ""}
    ubicar.escribir_csv(ruta, filas)
    print(t(f"{len(faltan)} lugares sin coordenadas precisas ({len(nuevos)} nuevos) en {ruta}.\n"
            f"Puedes llenar lat y lon a mano o, con tu permiso, buscarlos en OpenStreetMap con:\n"
            f"  python3 atlas.py ubicar {args.gedcom}",
            f"{len(faltan)} places without precise coordinates ({len(nuevos)} new) in {ruta}.\n"
            f"Fill in lat and lon by hand or, with your permission, look them up on OpenStreetMap with:\n"
            f"  python3 atlas.py geocode {args.gedcom}"))
    for lugar, n in faltan[:10]:
        print(f"  {n:>4}  {lugar}")


def cmd_ubicar(args):
    personas, _, _, raiz = _cargar(args)
    ruta = _ruta_lugares(args)
    mundo = geo.Mundo(args.idioma, ruta)
    filas = ubicar.leer_csv(ruta)
    faltan = ubicar.pendientes(personas, _ancestros(personas, raiz), mundo)
    por_buscar = [l for l, _ in faltan if l not in filas or (not filas[l]["lat"] and
                  (not filas[l]["fuente"] or (args.reintentar and filas[l]["fuente"] == "sin-resultado")))]
    por_buscar = por_buscar[:args.max]
    if not por_buscar:
        print(t(f"No hay lugares pendientes de buscar. Coordenadas en {ruta}.", f"No places left to look up. Coordinates in {ruta}."))
        return
    print(t(f"\nSe buscarán {len(por_buscar)} lugares en OpenStreetMap (nominatim.openstreetmap.org).\n"
            f"Solo se envía el texto de cada lugar, por ejemplo «{por_buscar[0]}»: ningún nombre de persona,\n"
            f"fecha ni el archivo. Una consulta por segundo: tardará unos {len(por_buscar) * 2 // 60 + 1} minutos.",
            f"\n{len(por_buscar)} places will be looked up on OpenStreetMap (nominatim.openstreetmap.org).\n"
            f"Only the text of each place is sent, for example \"{por_buscar[0]}\": no person's name,\n"
            f"no dates and not the file. One query per second: it will take about {len(por_buscar) * 2 // 60 + 1} minutes."))
    if not args.si:
        if not sys.stdin.isatty():
            print(t("\nPara continuar sin preguntar, añade --si (después de que la persona lo autorice).",
                    "\nTo continue without asking, add --si (after the person agrees)."), file=sys.stderr)
            sys.exit(3)
        if input(t("¿Continuar? [s/N] ", "Continue? [y/N] ")).strip().lower() not in ("s", "si", "sí", "y", "yes"):
            print(t("Cancelado.", "Cancelled."))
            return
    contexto = ubicar.Contexto(personas, _ancestros(personas, raiz), mundo)

    hallados = 0
    try:
        for i, lugar in enumerate(por_buscar, 1):
            try:
                r = ubicar.buscar(lugar, mundo, args.idioma, args.contacto, cerca=contexto.cerca(lugar))
            except OSError as e:
                print(t(f"  Sin conexión con OpenStreetMap ({e}). Lo guardado hasta ahora se conserva; vuelve a correr el comando.",
                        f"  No connection to OpenStreetMap ({e}). What was found so far is kept; run the command again."))
                break
            if r:
                hallados += 1
                filas[lugar] = {"lugar": lugar, "lat": r[0], "lon": r[1], "nombre": r[2], "fuente": "osm"}
                contexto.agregar(lugar, r[0], r[1])
            else:
                filas[lugar] = {"lugar": lugar, "lat": "", "lon": "", "nombre": "", "fuente": "sin-resultado"}
            print(f"  [{i}/{len(por_buscar)}] {'✓' if r else '·'} {lugar}" + (f"  →  {r[0]}, {r[1]}" if r else ""))
            if i % 10 == 0:
                ubicar.escribir_csv(ruta, filas)
            time.sleep(1.1)
    except KeyboardInterrupt:
        print(t("\nInterrumpido: lo encontrado hasta ahora se guarda.", "\nInterrupted: what was found so far is saved."))
    ubicar.escribir_csv(ruta, filas)
    print(t(f"\n{hallados} de {len(por_buscar)} lugares ubicados. Guardado en {ruta}.\n"
            f"Revisa la columna lat/lon si algo se ve raro y vuelve a construir el atlas: el archivo se usa solo.",
            f"\n{hallados} of {len(por_buscar)} places found. Saved in {ruta}.\n"
            f"Check the lat/lon columns if something looks odd, then build the atlas again: the file is picked up automatically."))


def principal(argv=None):
    ap = argparse.ArgumentParser(prog="atlas.py", description=t("Family Tree Map: un mapa animado e interactivo de tu árbol genealógico a partir de un GEDCOM.",
                                                                  "Family Tree Map: an animated, interactive map of your family tree, from a GEDCOM file."))
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("construir", aliases=["build"], help=t("genera la página HTML del atlas", "builds the atlas HTML page"))
    c.add_argument("gedcom", help=t("archivo .ged", ".ged file"))
    c.add_argument("-o", "--salida", default="atlas.html", help=t("archivo HTML de salida [atlas.html]", "output HTML file [atlas.html]"))
    c.add_argument("--raiz", help=t("persona raíz: ID del GEDCOM (@I1@), ID de FamilySearch o parte del nombre", "root person: GEDCOM ID (@I1@), FamilySearch ID or part of the name"))
    c.add_argument("--idioma", choices=["es", "en"], default=IDIOMA, help=t("idioma de la página [el del sistema]", "page language [system language]"))
    c.add_argument("--titulo", help=t("título principal (por defecto se genera a partir de los datos)", "main title (generated from the data by default)"))
    c.add_argument("--subtitulo", help=t("línea pequeña sobre el título", "small line above the title"))
    c.add_argument("--familia", help=t("apellido(s) de la familia para el encabezado", "family surname(s) for the header"))
    c.add_argument("--vivos", choices=["ocultar", "mostrar"], default="ocultar",
                   help=t("personas vivas: ocultar nombres y fechas (por defecto) o mostrarlas", "living people: hide names and dates (default) or show them"))
    c.add_argument("--regiones", help=t("JSON con grupos de regiones propios (ver ejemplos/)", "JSON with your own region groups (see ejemplos/)"))
    c.add_argument("--max-regiones", type=int, default=7, help=t("regiones con color propio, 2 a 7 [7]", "regions with their own colour, 2 to 7 [7]"))
    c.add_argument("--destacados", help=t("archivo de texto con personas a destacar (ver ejemplos/)", "text file with people to feature (see ejemplos/)"))
    c.add_argument("--lugares", help=t("CSV de coordenadas propias (por defecto, lugares.csv junto al GEDCOM si existe)", "CSV with your own coordinates (default: lugares.csv next to the GEDCOM, if present)"))
    c.add_argument("--json", help=t("carpeta donde guardar también los datos en JSON", "folder to also save the data as JSON"))
    c.set_defaults(fn=cmd_construir)

    d = sub.add_parser("demo", help=t("genera la página de ejemplo con una familia ficticia", "builds the example page with a fictional family"))
    d.add_argument("-o", "--salida", default="demo.html")
    d.add_argument("--idioma", choices=["es", "en"], default=IDIOMA)
    d.add_argument("--cta", action="store_true", help=argparse.SUPPRESS)  # para docs/: enlaza a «Haz tu mapa»
    d.set_defaults(fn=lambda a: cmd_construir(argparse.Namespace(
        gedcom=os.path.join(RAIZ_REPO, "ejemplos", "familia_ficticia.ged"), salida=a.salida, raiz=None,
        idioma=a.idioma, titulo=None, familia=None, vivos="ocultar", regiones=None,
        subtitulo=("Familia ficticia de ejemplo · Family Tree Map" if a.idioma == "es"
                   else "Fictional example family · Family Tree Map"),
        max_regiones=7, destacados=os.path.join(RAIZ_REPO, "ejemplos", "destacados_ficticios.txt"),
        lugares=None, json=None, cta=a.cta)))

    r = sub.add_parser("revisar", aliases=["check"], help=t("diagnóstico en JSON del archivo (útil para agentes)", "JSON diagnosis of the file (useful for agents)"))
    r.add_argument("gedcom")
    r.add_argument("--raiz")
    r.add_argument("--lugares")
    r.set_defaults(fn=cmd_revisar)

    p = sub.add_parser("personas", aliases=["people"], help=t("lista personas e IDs para elegir la raíz", "lists people and IDs to choose the root"))
    p.add_argument("gedcom")
    p.add_argument("--buscar", help=t("texto a buscar en el nombre", "text to search for in the name"))
    p.add_argument("--max", type=int, default=40)
    p.set_defaults(fn=cmd_personas)

    f = sub.add_parser("frontera", aliases=["frontier"], help=t("IDs de FamilySearch de los ancestros sin padres (para bajar más generaciones)", "FamilySearch IDs of parentless ancestors (to download more generations)"))
    f.add_argument("gedcom")
    f.add_argument("--raiz")
    f.add_argument("--desde", type=int, default=1, help=t("solo desde esta generación [1]", "only from this generation on [1]"))
    f.add_argument("-o", "--salida", help=t("archivo de salida (por defecto, la pantalla)", "output file (default: the screen)"))
    f.set_defaults(fn=cmd_frontera)

    l = sub.add_parser("lugares", aliases=["places"], help=t("anota en lugares.csv los lugares sin coordenadas, para llenarlos a mano", "lists places without coordinates in lugares.csv, to fill in by hand"))
    l.add_argument("gedcom")
    l.add_argument("--raiz")
    l.add_argument("--lugares", help=t("CSV de coordenadas (por defecto, lugares.csv junto al GEDCOM)", "coordinates CSV (default: lugares.csv next to the GEDCOM)"))
    l.add_argument("-o", "--salida", help=argparse.SUPPRESS)
    l.set_defaults(fn=cmd_lugares)

    u = sub.add_parser("ubicar", aliases=["geocode"], help=t("busca en OpenStreetMap las coordenadas de los lugares que no las tienen", "looks up on OpenStreetMap the coordinates of places that lack them"))
    u.add_argument("gedcom")
    u.add_argument("--raiz")
    u.add_argument("--lugares", help=t("CSV de coordenadas (por defecto, lugares.csv junto al GEDCOM)", "coordinates CSV (default: lugares.csv next to the GEDCOM)"))
    u.add_argument("--si", action="store_true", help=t("no preguntar antes de consultar (la persona ya lo autorizó)", "don't ask before querying (the person already agreed)"))
    u.add_argument("--max", type=int, default=2000, help=t("máximo de lugares a buscar en esta corrida [2000]", "maximum places to look up in this run [2000]"))
    u.add_argument("--reintentar", action="store_true", help=t("volver a buscar los que antes no se encontraron", "look up again those not found before"))
    u.add_argument("--idioma", choices=["es", "en"], default=IDIOMA)
    u.add_argument("--contacto", help=t("tu correo, opcional: Nominatim lo agradece si haces muchas consultas", "your email, optional: Nominatim appreciates it for many queries"))
    u.set_defaults(fn=cmd_ubicar)

    args = ap.parse_args(argv)
    args.fn(args)
