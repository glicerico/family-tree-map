"""Pruebas de Atlas ancestral. Solo usan la biblioteca estándar y la familia ficticia.

    python3 -m unittest discover pruebas
"""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from atlas import gedcom, geo, ubicar  # noqa: E402
from atlas.cli import principal  # noqa: E402

DEMO = os.path.join(RAIZ, "ejemplos", "familia_ficticia.ged")

MINI = """0 HEAD
1 CHAR UTF-8
0 @I1@ INDI
1 NAME Ana /Pérez Soto/
1 SEX F
1 BIRT
2 DATE 1990
2 PLAC Monterrey, Nuevo León, México
1 FAMC @F1@
0 @I2@ INDI
1 NAME Juan /Pérez Garza/
1 SEX M
1 BIRT
2 DATE ABT 1702
2 PLAC Cerralvo, Nuevo Reino de León, Nueva España
3 MAP
4 LATI N26.0900
4 LONG W99.6150
1 DEAT
2 DATE 12 MAR 1760
1 NOTE Primera línea de la nota
2 CONT segunda línea
2 CONC  continúa
1 FAMS @F1@
0 @I3@ INDI
1 NAME María /Soto/
1 SEX F
1 BIRT
2 DATE BEF 1710
2 PLAC Monterrey, Nuevo Reino de León, Nueva España
3 MAP
4 LATI N40.4167
4 LONG W3.7033
1 FAMS @F1@
0 @F1@ FAM
1 HUSB @I2@
1 WIFE @I3@
1 CHIL @I1@
0 TRLR
"""


def _silencio(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **k)


class Gedcom(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ruta = os.path.join(self.tmp.name, "mini.ged")
        with open(self.ruta, "w", encoding="utf-8") as fh:
            fh.write(MINI)

    def tearDown(self):
        self.tmp.cleanup()

    def test_lee_personas_familias_y_fechas(self):
        personas, familias, _ = gedcom.leer_gedcom(self.ruta)
        self.assertEqual(len(personas), 3)
        self.assertEqual(len(familias), 1)
        juan = personas["@I2@"]
        nac = next(e for e in juan["eventos"] if e["tag"] == "BIRT")
        self.assertEqual(nac["fecha"]["anio"], 1702)
        self.assertEqual(nac["fecha"]["cal"], "aprox")
        self.assertAlmostEqual(nac["lat"], 26.09)
        self.assertAlmostEqual(nac["lon"], -99.615)
        self.assertEqual(personas["@I1@"]["padre"], "@I2@")
        self.assertEqual(personas["@I1@"]["madre"], "@I3@")

    def test_notas_con_cont_y_conc(self):
        personas, _, _ = gedcom.leer_gedcom(self.ruta)
        nota = " ".join(personas["@I2@"]["notas"])
        self.assertIn("segunda línea", nota)
        self.assertIn("continúa", nota)

    def test_buscar_raiz(self):
        personas, _, _ = gedcom.leer_gedcom(self.ruta)
        self.assertEqual(gedcom.buscar_raiz(personas, "@I2@"), "@I2@")
        self.assertEqual(gedcom.buscar_raiz(personas, "María"), "@I3@")
        with self.assertRaises(SystemExit):
            gedcom.buscar_raiz(personas, "Pérez")  # ambiguo

    def test_ansel(self):
        texto = gedcom._ansel(b"Mu\xe4noz, Mar\xe2ia, M\xe8uller, Fran\xf0cois, \xc5Qu\xe2e?")
        self.assertEqual(texto, "Muñoz, María, Müller, François, ¿Qué?")


class Lugares(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = geo.Mundo("es")

    def test_nombres_historicos_y_regiones(self):
        casos = {
            "Reus, Tarragona, Cataluña, España": ("ES", "ES-T", "lugar"),
            "Durango, Vizcaya, País Vasco, España": ("ES", "ES-BI", "lugar"),
            "Cerralvo, Nuevo Reino de León, Nueva España": ("MX", "MX-NLE", "lugar"),
            "Zacatecas, México": ("MX", "MX-ZAC", "estado"),
            "Kingdom of Mexico": ("MX", None, "pais"),
            "Province of Pennsylvania, British Colonial America": ("US", "US-PA", "estado"),
            "San Andrés, Valladolid, Spain": ("ES", "ES-VA", "lugar"),
        }
        for texto, (pais, estado, nivel) in casos.items():
            paises, est, niv = self.m.leer_texto(texto)
            self.assertEqual((paises[0], est, niv), (pais, estado, nivel), texto)

    def test_descarta_coordenada_en_otro_pais(self):
        # «Monterrey, Nuevo Reino de León» con una coordenada en Madrid
        r = self.m.resolver("Monterrey, Nuevo Reino de León, Nueva España", 40.4167, -3.7033)
        self.assertEqual(r["pais"], "MX")
        self.assertLess(abs(r["lat"] - 25.67), 0.5)

    def test_respeta_coordenada_coherente(self):
        r = self.m.resolver("Cerralvo, Nuevo Reino de León, Nueva España", 26.09, -99.615)
        self.assertEqual((r["pais"], r["estado"]), ("MX", "MX-NLE"))
        self.assertAlmostEqual(r["lat"], 26.09)


class Ubicar(unittest.TestCase):
    """Sin red: se sustituye la consulta a Nominatim por respuestas fijas."""

    @classmethod
    def setUpClass(cls):
        cls.m = geo.Mundo("es")

    def _con(self, respuestas):
        original = ubicar._consultar
        ubicar._consultar = lambda params, idioma, contacto: respuestas.pop(0) if respuestas else []
        self.addCleanup(setattr, ubicar, "_consultar", original)

    def test_rechaza_calles_y_elige_el_homonimo_cercano(self):
        self._con([[
            {"lat": "20.61", "lon": "-105.23", "addresstype": "road", "name": "Sombrerete", "address": {"country_code": "mx"}},
            {"lat": "18.95", "lon": "-99.24", "addresstype": "suburb", "name": "Tlaltenango", "address": {"country_code": "mx"}},
            {"lat": "21.78", "lon": "-103.30", "addresstype": "town", "name": "Tlaltenango", "address": {"country_code": "mx"}},
        ]])
        r = ubicar.buscar("Tlaltenango, Nueva Galicia, Nueva España", self.m, pausa=0, cerca=(22.5, -102.8, 300))
        self.assertEqual(r[:2], (21.78, -103.3))

    def test_homonimo_lejano_queda_sin_ubicar(self):
        self._con([[{"lat": "18.95", "lon": "-99.24", "addresstype": "suburb", "name": "X", "address": {"country_code": "mx"}}]] * 3)
        r = ubicar.buscar("Tlaltenango, Nueva Galicia, Nueva España", self.m, pausa=0, cerca=(22.5, -102.8, 300))
        self.assertIsNone(r)

    def test_rechaza_otro_pais(self):
        self._con([[{"lat": "37.38", "lon": "-5.98", "addresstype": "city", "name": "Sevilla", "address": {"country_code": "es"}}]] * 3)
        self.assertIsNone(ubicar.buscar("Sevilla, Valle del Cauca, Colombia", self.m, pausa=0))

    def test_cola_y_prefijo(self):
        self.assertEqual(ubicar.cola("Cerralvo, Nuevo Reino de León, Nueva España"), "nuevo reino de leon, nueva espana")
        self.assertEqual(ubicar.PREFIJO_COLONIAL.sub("", "Real de Minas de Zacatecas"), "Zacatecas")


class Demo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.html = os.path.join(cls.tmp.name, "demo.html")
        cls.json = os.path.join(cls.tmp.name, "datos")
        _silencio(principal, ["construir", DEMO, "-o", cls.html, "--json", cls.json,
                              "--destacados", os.path.join(RAIZ, "ejemplos", "destacados_ficticios.txt"),
                              "--lugares", os.path.join(cls.tmp.name, "no_existe.csv")])
        with open(cls.html, encoding="utf-8") as fh:
            cls.pagina = fh.read()
        cls.datos = json.loads(re.search(r'<script type="application/json" id="datos">(.*?)</script>',
                                         cls.pagina, re.S).group(1))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_pagina_completa(self):
        sin_codigo = re.sub(r"<(script|style)\b.*?</\1>", "", self.pagina, flags=re.S)
        self.assertFalse(re.search(r"\{\{[A-Z]+\}\}|\[\[", sin_codigo), "quedaron marcadores sin reemplazar")
        self.assertIn('<html lang="es"', self.pagina)
        for clave in ("meta", "personas", "resumen", "mapa"):
            self.assertIn(clave, self.datos)
        m, r = self.datos["meta"], self.datos["resumen"]
        self.assertGreaterEqual(r["maxg"], 12)
        self.assertEqual(len(m["ramas"]), 4)
        self.assertTrue(m["destacados"], "el destacado de la demo debe resolverse")
        self.assertTrue(any(c["rel"] for c in r["parejas"] if c.get("rel")), "la demo tiene colapso de pedigrí")

    def test_vivos_ocultos(self):
        vivos = [p for p in self.datos["personas"] if p.get("viv")]
        self.assertEqual(len(vivos), 3)
        for p in vivos:
            self.assertIsNone(p["n"])
            self.assertEqual(p["bq"], "d")
        for nombre in ("Lucía Robles Ferrer", "Daniel Robles Quintero", "Elena Ferrer Lombardi", "Lucía", "Elena"):
            self.assertFalse(nombre in self.pagina, f"la página contiene el nombre de una persona viva: {nombre}")

    def test_correccion_de_coordenada(self):
        r = self.datos["resumen"]
        self.assertTrue(any("Monterrey" in c["lugar"] for c in r["correcciones"]))

    def test_ingles(self):
        ruta = os.path.join(self.tmp.name, "en.html")
        _silencio(principal, ["build", DEMO, "-o", ruta, "--idioma", "en", "--lugares", os.path.join(self.tmp.name, "x.csv")])
        with open(ruta, encoding="utf-8") as fh:
            html = fh.read()
        self.assertIn('<html lang="en"', html)
        self.assertTrue("Find an ancestor" in html, "falta el texto en inglés")

    def test_revisar_json(self):
        r = subprocess.run([sys.executable, os.path.join(RAIZ, "atlas.py"), "revisar", DEMO],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertTrue(d["ok"])
        self.assertEqual(d["raiz"]["nombre"], "Lucía Robles Ferrer")
        self.assertGreater(d["con_lugar_preciso"], 0.8 * d["ancestros"])


class Descarga(unittest.TestCase):
    def test_se_niega_sin_terminal(self):
        r = subprocess.run([sys.executable, os.path.join(RAIZ, "descargar", "familysearch.py"), "3"],
                           stdin=subprocess.DEVNULL, capture_output=True, text=True)
        self.assertEqual(r.returncode, 3)
        self.assertIn("terminal", r.stderr)
        self.assertFalse(os.path.exists(os.path.join(RAIZ, ".venv-descarga", "nunca")))


if __name__ == "__main__":
    unittest.main()
