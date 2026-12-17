"""Empaqueta el código para la versión en el navegador: docs/make/atlas.zip.

Pyodide descomprime este zip y ejecuta el mismo paquete `atlas` que usa la línea de comandos.
El zip es reproducible (fechas y orden fijos), y la prueba `test_zip_web_al_dia` avisa si alguien olvidó
regenerarlo después de cambiar el código.

    python3 herramientas/construir_web.py
"""
import io
import os
import sys
import zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINO = os.path.join(RAIZ, "docs", "make", "atlas.zip")


def archivos():
    for base, dirs, nombres in os.walk(os.path.join(RAIZ, "atlas")):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for n in sorted(nombres):
            if not n.endswith((".pyc", ".pyo")):
                yield os.path.join(base, n)
    yield os.path.join(RAIZ, "ejemplos", "familia_ficticia.ged")


def empaquetar():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for ruta in archivos():
            info = zipfile.ZipInfo(os.path.relpath(ruta, RAIZ).replace(os.sep, "/"), date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            with open(ruta, "rb") as fh:
                z.writestr(info, fh.read())
    return buf.getvalue()


if __name__ == "__main__":
    datos = empaquetar()
    if "--revisar" in sys.argv:  # compara el contenido, no los bytes: otra versión de zlib comprime distinto
        contenido = lambda b: {n: z.read(n) for z in [zipfile.ZipFile(io.BytesIO(b))] for n in z.namelist()}
        with open(DESTINO, "rb") as fh:
            al_dia = contenido(fh.read()) == contenido(datos)
        sys.exit(0 if al_dia else "docs/make/atlas.zip está desactualizado: python3 herramientas/construir_web.py")
    with open(DESTINO, "wb") as fh:
        fh.write(datos)
    print(f"{DESTINO} ({len(datos) / 1e6:.1f} MB)")
