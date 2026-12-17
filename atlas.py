#!/usr/bin/env python3
"""Family Tree Map: python3 atlas.py construir mi_arbol.ged"""
import os
import sys

if sys.version_info < (3, 8):
    sys.exit("Family Tree Map necesita Python 3.8 o más reciente.")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from atlas.cli import principal  # noqa: E402

if __name__ == "__main__":
    principal()
