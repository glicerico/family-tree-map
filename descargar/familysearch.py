#!/usr/bin/env python3
"""Descarga tu árbol de FamilySearch a un archivo GEDCOM.

Usa getmyancestors (https://github.com/Linekio/getmyancestors), un programa libre y no oficial
que se conecta con tu cuenta como lo harías tú en el navegador. Este script:

  * crea un entorno de Python aparte (.venv-descarga/) e instala getmyancestors 1.2.0;
  * te deja escribir tu usuario y tu contraseña directamente en esta terminal. getmyancestors
    los pide; este script nunca los ve ni los guarda, y no usa la opción que los guarda en disco;
  * descarga con calma (3 peticiones por segundo) a mis_datos/arbol.ged.

Uso, desde la carpeta del repositorio y en TU terminal:

  python3 descargar/familysearch.py                 # pregunta cuántas generaciones (10 por defecto)
  python3 descargar/familysearch.py 12              # 12 generaciones hacia atrás
  python3 descargar/familysearch.py 10 --persona KWZQ-123
                                                    # empezar desde otra persona (su ID de FamilySearch)
  python3 descargar/familysearch.py --ampliar 6     # 6 generaciones más sobre las puntas del árbol ya bajado

En Windows usa «py» en lugar de «python3».
"""
import argparse
import os
import shutil
import subprocess
import sys
import venv

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENV = os.path.join(REPO, ".venv-descarga")
DATOS = os.path.join(REPO, "mis_datos")
VERSION = "1.2.0"  # versión revisada; no se instala otra
RITMO = "3"


def bin_venv(nombre):
    carpeta = "Scripts" if os.name == "nt" else "bin"
    exe = nombre + (".exe" if os.name == "nt" else "")
    return os.path.join(VENV, carpeta, exe)


def preparar():
    py = bin_venv("python")
    if not os.path.exists(py):
        print("Creando un entorno aparte para getmyancestors (.venv-descarga/)…")
        venv.EnvBuilder(with_pip=True).create(VENV)
    instalado = subprocess.run([py, "-m", "pip", "show", "getmyancestors"], capture_output=True, text=True).stdout
    if f"Version: {VERSION}" not in instalado:
        print(f"Instalando getmyancestors {VERSION}…")
        subprocess.run([py, "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
                        f"getmyancestors=={VERSION}"], check=True)


def personas_en(ruta):
    with open(ruta, encoding="utf-8", errors="replace") as fh:
        return sum(1 for l in fh if l.startswith("0 @") and l.rstrip().endswith("INDI"))


def descargar(generaciones, persona, salida, log):
    cmd = [bin_venv("getmyancestors"), "-a", str(generaciones), "-m", "--no-memories",
           "--rate-limit", RITMO, "-o", salida, "-l", log]
    if persona:
        cmd[1:1] = ["-i"] + persona
    print("\nAhora getmyancestors te pedirá tu usuario y tu contraseña de FamilySearch.\n"
          "Escríbelos aquí; la contraseña no se ve mientras la tecleas. No se guardan.\n")
    r = subprocess.run(cmd)
    if r.returncode != 0 or not os.path.exists(salida) or os.path.getsize(salida) < 200:
        print(f"\nLa descarga no terminó bien. Revisa {os.path.relpath(log, REPO)}: suele ser la contraseña, "
              "la conexión o que FamilySearch pidió una pausa. Puedes volver a intentarlo.")
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("generaciones", nargs="?", type=int, help="generaciones hacia atrás (10 por defecto)")
    ap.add_argument("--persona", nargs="+", metavar="ID", help="ID(s) de FamilySearch desde donde empezar (por defecto, tú)")
    ap.add_argument("--ampliar", type=int, metavar="N", help="bajar N generaciones más sobre los ancestros sin padres de mis_datos/arbol.ged")
    args = ap.parse_args()

    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print("Este paso te pide tu contraseña de FamilySearch, así que debe correr en tu propia terminal,\n"
              "no a través de un agente ni de un programa que lea la salida. Abre una terminal en esta carpeta\n"
              "y escribe:  python3 descargar/familysearch.py", file=sys.stderr)
        sys.exit(3)
    if sys.version_info < (3, 8):
        sys.exit("Se necesita Python 3.8 o más nuevo.")
    os.makedirs(DATOS, exist_ok=True)
    preparar()
    arbol = os.path.join(DATOS, "arbol.ged")

    if args.ampliar:
        if not os.path.exists(arbol):
            sys.exit("Primero descarga tu árbol: python3 descargar/familysearch.py")
        frontera = os.path.join(DATOS, "frontera.txt")
        subprocess.run([sys.executable, os.path.join(REPO, "atlas.py"), "frontera", arbol, "-o", frontera], check=True)
        ids = [l.strip() for l in open(frontera, encoding="utf-8") if l.strip()]
        if not ids:
            sys.exit("Ningún ancestro sin padres tiene ID de FamilySearch: no hay por dónde ampliar.")
        print(f"\nSe bajarán {args.ampliar} generaciones más sobre {len(ids)} ancestros sin padres.")
        extra = os.path.join(DATOS, "extra.ged")
        descargar(args.ampliar, ids, extra, os.path.join(DATOS, "descarga_extra.log"))
        anterior = os.path.join(DATOS, "arbol_anterior.ged")
        shutil.copyfile(arbol, anterior)
        r = subprocess.run([bin_venv("mergemyancestors"), "-i", anterior, extra, "-o", arbol])
        if r.returncode != 0:
            shutil.copyfile(anterior, arbol)
            sys.exit("No se pudieron unir los archivos; tu árbol anterior quedó intacto.")
        print(f"\nListo: {personas_en(anterior):,} → {personas_en(arbol):,} personas en mis_datos/arbol.ged "
              "(la versión anterior quedó en mis_datos/arbol_anterior.ged).")
    else:
        n = args.generaciones
        if n is None:
            r = input("¿Cuántas generaciones hacia atrás quieres bajar? [10] ").strip()
            n = int(r) if r.isdigit() else 10
        if n > 14:
            print("Aviso: más de 14 generaciones puede tardar horas. Conviene bajar 10 y luego usar --ampliar.")
        if os.path.exists(arbol):
            shutil.copyfile(arbol, os.path.join(DATOS, "arbol_anterior.ged"))
        descargar(n, args.persona, arbol, os.path.join(DATOS, "descarga.log"))
        print(f"\nListo: {personas_en(arbol):,} personas en mis_datos/arbol.ged.")
    print("Ya puedes volver con tu agente y decirle «listo», o construir el atlas tú:\n"
          "  python3 atlas.py construir mis_datos/arbol.ged -o mis_datos/atlas.html")


if __name__ == "__main__":
    main()
