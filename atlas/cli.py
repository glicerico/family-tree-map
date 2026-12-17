"""Línea de comandos de Family Tree Map."""
import argparse
import csv
import json
import os
import sys
import time
from collections import Counter

from . import gedcom, geo, modelo, pagina, ubicar

RAIZ_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _cargar(args):
    print(f"Leyendo {args.gedcom}…")
    personas, familias, cab = gedcom.leer_gedcom(args.gedcom)
    raiz = gedcom.buscar_raiz(personas, getattr(args, "raiz", None))
    print(f"  {len(personas):,} personas, {len(familias):,} familias. Raíz: {personas[raiz]['completo']} ({raiz})")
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
        print(f"  Usando coordenadas de {lugares}")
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
    print("Ubicando lugares y calculando el árbol…")
    meta, personas_out, resumen = modelo.construir(personas, familias, raiz, mundo, opciones)
    if args.json:
        os.makedirs(args.json, exist_ok=True)
        for nombre, obj in (("meta", meta), ("personas", personas_out), ("resumen", resumen)):
            with open(os.path.join(args.json, nombre + ".json"), "w", encoding="utf-8") as fh:
                json.dump(obj, fh, ensure_ascii=False, indent=1)
    tam = pagina.generar(meta, personas_out, resumen, args.salida)
    con_lugar = sum(1 for p in personas_out if p.get("bla") is not None)
    print(f"\n  {len(personas_out):,} ancestros directos en {resumen['maxg']} generaciones; "
          f"{con_lugar:,} con lugar en el mapa.")
    print(f"  Regiones: " + ", ".join(r["n"] or r["k"] for r in meta["regiones"] if r["n"]))
    if resumen["correcciones"]:
        print(f"  {len(resumen['correcciones'])} lugares con coordenadas corregidas o descartadas.")
    sin = sum(1 for p in personas_out if p.get("bla") is None)
    if sin > len(personas_out) * 0.3:
        print(f"  Aviso: {sin} ancestros no tienen lugar ubicable.")
    vagos = sum(1 for p in personas_out if p.get("bla") is not None and p.get("bpr") != "lugar")
    if vagos > len(personas_out) * 0.4:
        print(f"  Aviso: {vagos} ancestros solo tienen estado o país (se dibujan como círculos, sin líneas).\n"
              f"  Tu archivo no trae coordenadas: ubícalos con `python3 atlas.py ubicar {args.gedcom}`.")
    if args.vivos == "mostrar":
        print("  Aviso: --vivos mostrar incluye nombres y fechas de personas vivas. No la publiques sin su permiso.")
    print(f"\nListo en {time.time() - t0:.0f} s: {args.salida} ({tam / 1e6:.1f} MB). Ábrelo con tu navegador.")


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
        aviso("no_se_pudo_leer", f"No se pudo leer el archivo: {e}", True)
        print(json.dumps(informe, ensure_ascii=False, indent=1))
        sys.exit(2)
    informe.update(personas=len(personas), familias=len(familias), programa=cab.get("programa_nombre") or cab.get("programa"))
    if not personas:
        aviso("vacio", "El archivo no tiene personas: ¿es un GEDCOM?", True)
        print(json.dumps(informe, ensure_ascii=False, indent=1))
        sys.exit(2)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            raiz = gedcom.buscar_raiz(personas, args.raiz)
    except SystemExit as e:
        aviso("raiz", str(e.code or e), True)
        informe["siguiente"].append("python3 atlas.py personas ARCHIVO --buscar NOMBRE  (y luego --raiz con el ID)")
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
        aviso("raiz_sin_padres", f"La raíz elegida ({r['completo']}) no tiene padres en el archivo. "
              "Probablemente no es la persona correcta: usa el comando personas y elige otra con --raiz.", True)
    elif len(anc) < 15:
        aviso("pocos_ancestros", f"Solo {len(anc)} ancestros: el atlas lucirá vacío. Baja más generaciones.")
    if anc and con < .5 * len(anc):
        aviso("pocos_lugares", f"Solo {con} de {len(anc)} ancestros tienen un lugar ubicable.")
        informe["siguiente"].append(f"python3 atlas.py lugares {args.gedcom}  (llena lat/lon y usa --lugares)")
    elif anc and precisos < .6 * len(anc):
        aviso("lugares_vagos", f"Solo {precisos} de {len(anc)} ancestros tienen un lugar con coordenadas precisas; "
              "los demás se dibujan como círculos sin líneas. El archivo no trae coordenadas: hay que ubicarlos.")
        informe["siguiente"].append(f"python3 atlas.py ubicar {args.gedcom} --si  (consulta OpenStreetMap; "
                                    "pide permiso antes: solo se envían los nombres de los lugares)")
    if res["maxg"] >= 5:
        sin_padres = sum(1 for p in anc if not p.get("f") and not p.get("m"))
        if sin_padres and r["fsid"]:
            informe["siguiente"].append("Para bajar más generaciones: python3 atlas.py frontera ARCHIVO -o frontera.txt "
                                        "y luego descargar/familysearch.sh --ampliar frontera.txt")
    informe["siguiente"].append(f"python3 atlas.py construir {args.gedcom}" + (f" --raiz {args.raiz}" if args.raiz else "")
                                + " -o salida/atlas.html")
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
        print(f"… y {len(filas) - args.max} más (usa --buscar)")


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
        print("No hay ancestros sin padres con ID de FamilySearch.", file=sys.stderr)
    salida = open(args.salida, "w") if args.salida else sys.stdout
    for i in ids:
        print(i, file=salida)
    if args.salida:
        salida.close()
        print(f"{len(ids)} IDs escritos en {args.salida}", file=sys.stderr)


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
        print("Todos los lugares de tus ancestros tienen coordenadas precisas. Nada que hacer.")
        return
    for lugar, _ in nuevos:
        filas[lugar] = {"lugar": lugar, "lat": "", "lon": "", "nombre": "", "fuente": ""}
    ubicar.escribir_csv(ruta, filas)
    print(f"{len(faltan)} lugares sin coordenadas precisas ({len(nuevos)} nuevos) en {ruta}.\n"
          f"Puedes llenar lat y lon a mano o, con tu permiso, buscarlos en OpenStreetMap con:\n"
          f"  python3 atlas.py ubicar {args.gedcom}")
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
        print(f"No hay lugares pendientes de buscar. Coordenadas en {ruta}.")
        return
    print(f"\nSe buscarán {len(por_buscar)} lugares en OpenStreetMap (nominatim.openstreetmap.org).\n"
          f"Solo se envía el texto de cada lugar, por ejemplo «{por_buscar[0]}»: ningún nombre de persona,\n"
          f"fecha ni el archivo. Una consulta por segundo: tardará unos {len(por_buscar) * 2 // 60 + 1} minutos.")
    if not args.si:
        if not sys.stdin.isatty():
            print("\nPara continuar sin preguntar, añade --si (después de que la persona lo autorice).", file=sys.stderr)
            sys.exit(3)
        if input("¿Continuar? [s/N] ").strip().lower() not in ("s", "si", "sí", "y", "yes"):
            print("Cancelado.")
            return
    # contexto: dónde están los lugares ya ubicados que comparten la «cola» del texto
    contexto = {}
    for x in _ancestros(personas, raiz):
        for e in personas[x]["eventos"]:
            if e.get("lugar") and ubicar.cola(e["lugar"]):
                r = mundo.resolver(e["lugar"], e.get("lat"), e.get("lon"))
                if r["lat"] is not None and not r.get("aprox") and r.get("como") != "descartado":
                    contexto.setdefault(ubicar.cola(e["lugar"]), []).append((r["lat"], r["lon"]))

    def cerca(lugar):
        pts = contexto.get(ubicar.cola(lugar) or "", [])
        if len(pts) < 2:
            return None
        c = (sorted(p[0] for p in pts)[len(pts) // 2], sorted(p[1] for p in pts)[len(pts) // 2])
        dist = sorted(ubicar._km(c, p) for p in pts)
        return c + (max(250, 3 * dist[len(dist) // 2]),)

    hallados = 0
    try:
        for i, lugar in enumerate(por_buscar, 1):
            try:
                r = ubicar.buscar(lugar, mundo, args.idioma, args.contacto, cerca=cerca(lugar))
            except OSError as e:
                print(f"  Sin conexión con OpenStreetMap ({e}). Lo guardado hasta ahora se conserva; vuelve a correr el comando.")
                break
            if r:
                hallados += 1
                filas[lugar] = {"lugar": lugar, "lat": r[0], "lon": r[1], "nombre": r[2], "fuente": "osm"}
                if ubicar.cola(lugar):
                    contexto.setdefault(ubicar.cola(lugar), []).append((r[0], r[1]))
            else:
                filas[lugar] = {"lugar": lugar, "lat": "", "lon": "", "nombre": "", "fuente": "sin-resultado"}
            print(f"  [{i}/{len(por_buscar)}] {'✓' if r else '·'} {lugar}" + (f"  →  {r[0]}, {r[1]}" if r else ""))
            if i % 10 == 0:
                ubicar.escribir_csv(ruta, filas)
            time.sleep(1.1)
    except KeyboardInterrupt:
        print("\nInterrumpido: lo encontrado hasta ahora se guarda.")
    ubicar.escribir_csv(ruta, filas)
    print(f"\n{hallados} de {len(por_buscar)} lugares ubicados. Guardado en {ruta}.\n"
          f"Revisa la columna lat/lon si algo se ve raro y vuelve a construir el atlas: el archivo se usa solo.")


def principal(argv=None):
    ap = argparse.ArgumentParser(prog="atlas.py", description="Family Tree Map: un mapa animado e interactivo de tu árbol genealógico a partir de un GEDCOM.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("construir", aliases=["build"], help="genera la página HTML del atlas")
    c.add_argument("gedcom", help="archivo .ged")
    c.add_argument("-o", "--salida", default="atlas.html", help="archivo HTML de salida [atlas.html]")
    c.add_argument("--raiz", help="persona raíz: ID del GEDCOM (@I1@), ID de FamilySearch o parte del nombre")
    c.add_argument("--idioma", choices=["es", "en"], default="es", help="idioma de la página [es]")
    c.add_argument("--titulo", help="título principal (por defecto se genera a partir de los datos)")
    c.add_argument("--subtitulo", help="línea pequeña sobre el título")
    c.add_argument("--familia", help="apellido(s) de la familia para el encabezado")
    c.add_argument("--vivos", choices=["ocultar", "mostrar"], default="ocultar",
                   help="personas vivas: ocultar nombres y fechas (por defecto) o mostrarlas")
    c.add_argument("--regiones", help="JSON con grupos de regiones propios (ver ejemplos/)")
    c.add_argument("--max-regiones", type=int, default=7, help="regiones con color propio, 2 a 7 [7]")
    c.add_argument("--destacados", help="archivo de texto con personas a destacar (ver ejemplos/)")
    c.add_argument("--lugares", help="CSV de coordenadas propias (por defecto, lugares.csv junto al GEDCOM si existe)")
    c.add_argument("--json", help="carpeta donde guardar también los datos en JSON")
    c.set_defaults(fn=cmd_construir)

    d = sub.add_parser("demo", help="genera la página de ejemplo con una familia ficticia")
    d.add_argument("-o", "--salida", default="demo.html")
    d.add_argument("--idioma", choices=["es", "en"], default="es")
    d.set_defaults(fn=lambda a: cmd_construir(argparse.Namespace(
        gedcom=os.path.join(RAIZ_REPO, "ejemplos", "familia_ficticia.ged"), salida=a.salida, raiz=None,
        idioma=a.idioma, titulo=None, familia=None, vivos="ocultar", regiones=None,
        subtitulo=("Familia ficticia de ejemplo · Family Tree Map" if a.idioma == "es"
                   else "Fictional example family · Family Tree Map"),
        max_regiones=7, destacados=os.path.join(RAIZ_REPO, "ejemplos", "destacados_ficticios.txt"),
        lugares=None, json=None)))

    r = sub.add_parser("revisar", aliases=["check"], help="diagnóstico en JSON del archivo (útil para agentes)")
    r.add_argument("gedcom")
    r.add_argument("--raiz")
    r.add_argument("--lugares")
    r.set_defaults(fn=cmd_revisar)

    p = sub.add_parser("personas", aliases=["people"], help="lista personas e IDs para elegir la raíz")
    p.add_argument("gedcom")
    p.add_argument("--buscar", help="texto a buscar en el nombre")
    p.add_argument("--max", type=int, default=40)
    p.set_defaults(fn=cmd_personas)

    f = sub.add_parser("frontera", aliases=["frontier"], help="IDs de FamilySearch de los ancestros sin padres (para bajar más generaciones)")
    f.add_argument("gedcom")
    f.add_argument("--raiz")
    f.add_argument("--desde", type=int, default=1, help="solo desde esta generación [1]")
    f.add_argument("-o", "--salida", help="archivo de salida (por defecto, la pantalla)")
    f.set_defaults(fn=cmd_frontera)

    l = sub.add_parser("lugares", aliases=["places"], help="anota en lugares.csv los lugares sin coordenadas, para llenarlos a mano")
    l.add_argument("gedcom")
    l.add_argument("--raiz")
    l.add_argument("--lugares", help="CSV de coordenadas (por defecto, lugares.csv junto al GEDCOM)")
    l.add_argument("-o", "--salida", help=argparse.SUPPRESS)
    l.set_defaults(fn=cmd_lugares)

    u = sub.add_parser("ubicar", aliases=["geocode"], help="busca en OpenStreetMap las coordenadas de los lugares que no las tienen")
    u.add_argument("gedcom")
    u.add_argument("--raiz")
    u.add_argument("--lugares", help="CSV de coordenadas (por defecto, lugares.csv junto al GEDCOM)")
    u.add_argument("--si", action="store_true", help="no preguntar antes de consultar (la persona ya lo autorizó)")
    u.add_argument("--max", type=int, default=2000, help="máximo de lugares a buscar en esta corrida [2000]")
    u.add_argument("--reintentar", action="store_true", help="volver a buscar los que antes no se encontraron")
    u.add_argument("--idioma", choices=["es", "en"], default="es")
    u.add_argument("--contacto", help="tu correo, opcional: Nominatim lo agradece si haces muchas consultas")
    u.set_defaults(fn=cmd_ubicar)

    args = ap.parse_args(argv)
    args.fn(args)
