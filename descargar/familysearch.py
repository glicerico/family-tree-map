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


def _es():
    v = os.environ.get("FTM_LANG") or os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or ""
    if not v:
        import locale
        try:
            v = locale.getlocale()[0] or ""
        except ValueError:
            v = ""
    return v.lower().startswith(("es", "spanish"))


ES = _es()


def t(es, en):
    """Mensajes en el idioma del sistema (FTM_LANG=es|en para forzarlo)."""
    return es if ES else en


def bin_venv(nombre):
    carpeta = "Scripts" if os.name == "nt" else "bin"
    exe = nombre + (".exe" if os.name == "nt" else "")
    return os.path.join(VENV, carpeta, exe)


def preparar():
    py = bin_venv("python")
    if not os.path.exists(py):
        print(t("Creando un entorno aparte para getmyancestors (.venv-descarga/)…", "Creating a separate environment for getmyancestors (.venv-descarga/)…"))
        try:
            venv.EnvBuilder(with_pip=True).create(VENV)
        except (subprocess.CalledProcessError, OSError):
            shutil.rmtree(VENV, ignore_errors=True)  # no dejar un entorno a medias
            sys.exit(t("No se pudo crear el entorno de Python. En Ubuntu, Debian o Mint falta un paquete; instálalo con:\n"
                       "  sudo apt install python3-venv\ny vuelve a correr este script.",
                       "Could not create the Python environment. On Ubuntu, Debian or Mint a package is missing; install it with:\n"
                       "  sudo apt install python3-venv\nthen run this script again."))
    instalado = subprocess.run([py, "-m", "pip", "show", "getmyancestors"], capture_output=True, text=True).stdout
    if f"Version: {VERSION}" not in instalado:
        print(t(f"Instalando getmyancestors {VERSION}…", f"Installing getmyancestors {VERSION}…"))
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
    print(t("\nAhora getmyancestors te pedirá tu usuario y tu contraseña de FamilySearch.\n"
            "Escríbelos aquí; la contraseña no se ve mientras la tecleas. No se guardan.\n",
            "\ngetmyancestors will now ask for your FamilySearch username and password.\n"
            "Type them here; the password stays invisible while you type. They are not saved.\n"))
    r = subprocess.run(cmd)
    if r.returncode != 0 or not os.path.exists(salida) or os.path.getsize(salida) < 200:
        print(t(f"\nLa descarga no terminó bien. Revisa {os.path.relpath(log, REPO)}: suele ser la contraseña, "
                "la conexión o que FamilySearch pidió una pausa. Puedes volver a intentarlo.",
                f"\nThe download did not finish. Check {os.path.relpath(log, REPO)}: it is usually the password, "
                "the connection or FamilySearch asking for a pause. You can try again."))
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("generaciones", nargs="?", type=int, help=t("generaciones hacia atrás (10 por defecto)", "generations back (default 10)"))
    ap.add_argument("--persona", nargs="+", metavar="ID", help=t("ID(s) de FamilySearch desde donde empezar (por defecto, tú)", "FamilySearch ID(s) to start from (default: you)"))
    ap.add_argument("--ampliar", type=int, metavar="N", help=t("bajar N generaciones más sobre los ancestros sin padres de mis_datos/arbol.ged", "download N more generations above the parentless ancestors in mis_datos/arbol.ged"))
    args = ap.parse_args()

    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print(t("Este paso te pide tu contraseña de FamilySearch, así que debe correr en tu propia terminal,\n"
                "no a través de un agente ni de un programa que lea la salida. Abre una terminal en esta carpeta\n"
                "y escribe:  python3 descargar/familysearch.py",
                "This step asks for your FamilySearch password, so it must run in your own terminal,\n"
                "not through an agent or a program that reads its output. Open a terminal in this folder\n"
                "and type:  python3 descargar/familysearch.py"), file=sys.stderr)
        sys.exit(3)
    if sys.version_info < (3, 8):
        sys.exit(t("Se necesita Python 3.8 o más nuevo.", "Python 3.8 or newer is needed."))
    os.makedirs(DATOS, exist_ok=True)
    preparar()
    arbol = os.path.join(DATOS, "arbol.ged")

    if args.ampliar:
        if not os.path.exists(arbol):
            sys.exit(t("Primero descarga tu árbol: python3 descargar/familysearch.py", "Download your tree first: python3 descargar/familysearch.py"))
        frontera = os.path.join(DATOS, "frontera.txt")
        subprocess.run([sys.executable, os.path.join(REPO, "atlas.py"), "frontera", arbol, "-o", frontera], check=True)
        ids = [l.strip() for l in open(frontera, encoding="utf-8") if l.strip()]
        if not ids:
            sys.exit(t("Ningún ancestro sin padres tiene ID de FamilySearch: no hay por dónde ampliar.", "No parentless ancestor has a FamilySearch ID: nothing to extend from."))
        print(t(f"\nSe bajarán {args.ampliar} generaciones más sobre {len(ids)} ancestros sin padres.", f"\n{args.ampliar} more generations will be downloaded above {len(ids)} parentless ancestors."))
        extra = os.path.join(DATOS, "extra.ged")
        descargar(args.ampliar, ids, extra, os.path.join(DATOS, "descarga_extra.log"))
        anterior = os.path.join(DATOS, "arbol_anterior.ged")
        shutil.copyfile(arbol, anterior)
        r = subprocess.run([bin_venv("mergemyancestors"), "-i", anterior, extra, "-o", arbol])
        if r.returncode != 0:
            shutil.copyfile(anterior, arbol)
            sys.exit(t("No se pudieron unir los archivos; tu árbol anterior quedó intacto.", "The files could not be merged; your previous tree is untouched."))
        print(t(f"\nListo: {personas_en(anterior):,} → {personas_en(arbol):,} personas en mis_datos/arbol.ged "
                "(la versión anterior quedó en mis_datos/arbol_anterior.ged).",
                f"\nDone: {personas_en(anterior):,} → {personas_en(arbol):,} people in mis_datos/arbol.ged "
                "(the previous version is in mis_datos/arbol_anterior.ged)."))
    else:
        n = args.generaciones
        if n is None:
            r = input(t("¿Cuántas generaciones hacia atrás quieres bajar? [10] ", "How many generations back do you want to download? [10] ")).strip()
            n = int(r) if r.isdigit() else 10
        if n > 14:
            print(t("Aviso: más de 14 generaciones puede tardar horas. Conviene bajar 10 y luego usar --ampliar.", "Note: more than 14 generations can take hours. Better download 10 and then use --ampliar."))
        if os.path.exists(arbol):
            shutil.copyfile(arbol, os.path.join(DATOS, "arbol_anterior.ged"))
        descargar(n, args.persona, arbol, os.path.join(DATOS, "descarga.log"))
        print(t(f"\nListo: {personas_en(arbol):,} personas en mis_datos/arbol.ged.", f"\nDone: {personas_en(arbol):,} people in mis_datos/arbol.ged."))
    print(t("Ya puedes volver con tu agente y decirle «listo», o construir el atlas tú:\n"
            "  python3 atlas.py construir mis_datos/arbol.ged -o mis_datos/atlas.html\n"
            "o soltar mis_datos/arbol.ged en https://glicerico.github.io/family-tree-map/make/",
            "Now go back to your agent and say \"done\", or build the atlas yourself:\n"
            "  python3 atlas.py build mis_datos/arbol.ged -o mis_datos/atlas.html\n"
            "or drop mis_datos/arbol.ged on https://glicerico.github.io/family-tree-map/make/"))


if __name__ == "__main__":
    main()
