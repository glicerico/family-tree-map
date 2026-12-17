"""Idioma de los mensajes de la línea de comandos: el del sistema, o FTM_LANG=es|en para forzarlo."""
import locale
import os


def _detectar():
    v = os.environ.get("FTM_LANG") or os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or ""
    if not v:
        try:
            v = locale.getlocale()[0] or ""  # Windows: «Spanish_Mexico», «es_MX»…
        except ValueError:
            v = ""
    v = v.lower()
    return "es" if v.startswith("es") or v.startswith("spanish") else "en"


IDIOMA = _detectar()


def t(es, en):
    return es if IDIOMA == "es" else en
