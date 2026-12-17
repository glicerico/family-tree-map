"""Genera ejemplos/familia_ficticia.ged: un árbol INVENTADO para la demo y las pruebas.

Todas las personas son ficticias. Los lugares y los hechos históricos de fondo son reales
(Zacatecas minera, vascos en Sonora, irlandeses en Arizona, exilio republicano de 1939,
vénetos de Segusino que fundaron Chipilo en 1882). Siempre produce el mismo archivo.

Uso: python3 herramientas/generar_demo.py
"""
import os
import random

R = random.Random(20261217)
SALIDA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ejemplos", "familia_ficticia.ged")

# lugar: (texto colonial o antiguo, texto moderno, lat, lon)
L = {
    "gdl": ("Guadalajara, Nueva Galicia, Nueva España", "Guadalajara, Jalisco, México", 20.677, -103.347),
    "zac": ("Real de Minas de Zacatecas, Nueva Galicia, Nueva España", "Zacatecas, Zacatecas, México", 22.770, -102.583),
    "jer": ("Jerez, Nueva Galicia, Nueva España", "Jerez de García Salinas, Zacatecas, México", 22.649, -102.990),
    "fre": ("Fresnillo, Nueva Galicia, Nueva España", "Fresnillo, Zacatecas, México", 23.175, -102.870),
    "som": ("Sombrerete, Nueva Galicia, Nueva España", "Sombrerete, Zacatecas, México", 23.636, -103.640),
    "tla": ("Tlaltenango, Nueva Galicia, Nueva España", "Tlaltenango de Sánchez Román, Zacatecas, México", 21.781, -103.304),
    "teo": ("Teocaltiche, Nueva Galicia, Nueva España", "Teocaltiche, Jalisco, México", 21.435, -102.573),
    "lag": ("Santa María de los Lagos, Nueva Galicia, Nueva España", "Lagos de Moreno, Jalisco, México", 21.356, -101.930),
    "ags": ("Aguascalientes, Nueva Galicia, Nueva España", "Aguascalientes, Aguascalientes, México", 21.882, -102.291),
    "juc": ("Juchipila, Nueva Galicia, Nueva España", "Juchipila, Zacatecas, México", 21.408, -103.116),
    "mty": ("Monterrey, Nuevo Reino de León, Nueva España", "Monterrey, Nuevo León, México", 25.671, -100.309),
    "her": ("Pitic, Provincia de Sonora, Nueva España", "Hermosillo, Sonora, México", 29.073, -110.956),
    "ala": ("Real de los Álamos, Provincia de Sonora, Nueva España", "Álamos, Sonora, México", 27.027, -108.940),
    "arz": ("Arizpe, Provincia de Sonora, Nueva España", "Arizpe, Sonora, México", 30.335, -110.166),
    "ure": ("Ures, Provincia de Sonora, Nueva España", "Ures, Sonora, México", 29.428, -110.389),
    "cul": ("Culiacán, Provincia de Sinaloa, Nueva España", "Culiacán, Sinaloa, México", 24.809, -107.394),
    "hor": ("San Miguel de Horcasitas, Provincia de Sonora, Nueva España", "San Miguel de Horcasitas, Sonora, México", 29.484, -110.733),
    "pue": ("Puebla de los Ángeles, Nueva España", "Puebla, Puebla, México", 19.041, -98.206),
    "chi": ("Chipilo, Puebla, México", "Chipilo, Puebla, México", 18.988, -98.330),
    "atl": ("Atlixco, Puebla, México", "Atlixco, Puebla, México", 18.908, -98.437),
    "ver": ("Veracruz, Nueva España", "Veracruz, Veracruz, México", 19.173, -96.134),
    "cdmx": ("Ciudad de México, Nueva España", "Ciudad de México, México", 19.433, -99.133),
    "sev": ("Sevilla, Sevilla, Andalucía, España", None, 37.389, -5.984),
    "jfr": ("Jerez de la Frontera, Cádiz, Andalucía, España", None, 36.686, -6.136),
    "eci": ("Écija, Sevilla, Andalucía, España", None, 37.541, -5.083),
    "mog": ("Moguer, Huelva, Andalucía, España", None, 37.275, -6.838),
    "lle": ("Llerena, Badajoz, Extremadura, España", None, 38.237, -6.016),
    "tru": ("Trujillo, Cáceres, Extremadura, España", None, 39.460, -5.882),
    "med": ("Medellín, Badajoz, Extremadura, España", None, 38.963, -5.958),
    "cac": ("Cáceres, Cáceres, Extremadura, España", None, 39.475, -6.372),
    "tol": ("Toledo, Toledo, Castilla-La Mancha, España", None, 39.863, -4.027),
    "bur": ("Burgos, Burgos, Castilla y León, España", None, 42.344, -3.697),
    "dur": ("Durango, Vizcaya, País Vasco, España", None, 43.171, -2.633),
    "ona": ("Oñati, Guipúzcoa, País Vasco, España", None, 43.033, -2.413),
    "azp": ("Azpeitia, Guipúzcoa, País Vasco, España", None, 43.182, -2.266),
    "bil": ("Bilbao, Vizcaya, País Vasco, España", None, 43.263, -2.935),
    "lal": ("San Cristóbal de La Laguna, Tenerife, Canarias, España", None, 28.487, -16.315),
    "bcn": ("Barcelona, Barcelona, Cataluña, España", None, 41.385, 2.173),
    "vic": ("Vic, Barcelona, Cataluña, España", None, 41.930, 2.254),
    "man": ("Manresa, Barcelona, Cataluña, España", None, 41.729, 1.828),
    "gir": ("Girona, Girona, Cataluña, España", None, 41.979, 2.821),
    "olo": ("Olot, Girona, Cataluña, España", None, 42.181, 2.490),
    "reu": ("Reus, Tarragona, Cataluña, España", None, 41.155, 1.107),
    "seg": ("Segusino, Treviso, Veneto, Italia", None, 45.918, 11.955),
    "val": ("Valdobbiadene, Treviso, Veneto, Italia", None, 45.900, 12.033),
    "que": ("Quero, Belluno, Veneto, Italia", None, 45.922, 11.930),
    "fel": ("Feltre, Belluno, Veneto, Italia", None, 46.018, 11.910),
    "ala_p": ("Alano di Piave, Belluno, Veneto, Italia", None, 45.906, 11.909),
    "opo": ("Porto, Porto, Portugal", None, 41.158, -8.629),
    "bra": ("Braga, Braga, Portugal", None, 41.545, -8.427),
    "cor": ("Cork, County Cork, Ireland", None, 51.898, -8.471),
    "kin": ("Kinsale, County Cork, Ireland", None, 51.706, -8.522),
    "ski": ("Skibbereen, County Cork, Ireland", None, 51.551, -9.263),
    "ban": ("Bandon, County Cork, Ireland", None, 51.746, -8.742),
    "bos": ("Boston, Suffolk, Massachusetts, United States", None, 42.360, -71.058),
    "tuc": ("Tucson, Pima, Arizona, United States", None, 32.222, -110.975),
    "bis": ("Bisbee, Cochise, Arizona, United States", None, 31.448, -109.928),
}
REGION = {
    "nueva_galicia": ["zac", "jer", "fre", "som", "tla", "teo", "lag", "ags", "juc", "gdl"],
    "sonora": ["her", "ala", "arz", "ure", "cul", "hor"],
    "andalucia": ["sev", "jfr", "eci", "mog"],
    "extremadura": ["lle", "tru", "med", "cac"],
    "castilla": ["tol", "bur"],
    "vasco": ["dur", "ona", "azp", "bil"],
    "canarias": ["lal"],
    "portugal": ["opo", "bra"],
    "cataluna": ["bcn", "vic", "man", "gir", "olo", "reu"],
    "veneto": ["seg", "val", "que", "fel", "ala_p"],
    "irlanda": ["cor", "kin", "ski", "ban"],
}
NOM_H = ["Juan", "Pedro", "Francisco", "José", "Diego", "Antonio", "Andrés", "Miguel", "Cristóbal", "Lorenzo",
         "Nicolás", "Tomás", "Bartolomé", "Alonso", "Gaspar", "Matías", "Ignacio", "Manuel", "Felipe", "Agustín"]
NOM_M = ["María", "Ana", "Isabel", "Juana", "Catalina", "Francisca", "Leonor", "Beatriz", "Inés", "Josefa",
         "Gertrudis", "Micaela", "Antonia", "Teresa", "Manuela", "Rita", "Luisa", "Clara", "Mariana", "Ursula"]
NOMBRES = {
    "cat_h": ["Jordi", "Josep", "Joan", "Pere", "Jaume", "Francesc", "Antoni", "Miquel", "Ramon", "Narcís"],
    "cat_m": ["Montserrat", "Maria", "Anna", "Teresa", "Margarida", "Rosa", "Núria", "Josefa", "Eulàlia", "Caterina"],
    "ita_h": ["Giovanni", "Giuseppe", "Angelo", "Pietro", "Antonio", "Luigi", "Domenico", "Francesco", "Bortolo", "Giacomo"],
    "ita_m": ["Maria", "Giulia", "Teresa", "Angela", "Caterina", "Lucia", "Domenica", "Anna", "Rosa", "Margherita"],
    "irl_h": ["Patrick", "John", "Michael", "Daniel", "Timothy", "Denis", "Jeremiah", "Cornelius", "Thomas", "James"],
    "irl_m": ["Mary", "Margaret", "Ellen", "Johanna", "Catherine", "Bridget", "Honora", "Julia", "Ann", "Abigail"],
}
APELLIDOS = {
    "nueva_galicia": ["Robles", "Ibarra", "Delgado", "Macías", "Ruvalcaba", "Villalobos", "Saldívar", "Muñoz", "Sandoval",
                      "Bañuelos", "Rentería", "Llamas", "Pinedo", "Valdés", "Haro", "Gamboa", "Carrillo", "Escobedo"],
    "sonora": ["Quintero", "Encinas", "Corella", "Durazo", "Escalante", "Monteverde", "Morales", "Bustamante", "Gándara", "Moreno"],
    "andalucia": ["Ruiz", "Cabrera", "Ortega", "Moreno", "Navarro", "Medina", "Rojas", "Lucena"],
    "extremadura": ["Carvajal", "Sánchez", "Hinojosa", "Pizarro", "Orellana", "Chaves", "Becerra", "Solís"],
    "castilla": ["Salazar", "Velasco", "Mendoza", "Arellano", "Castañeda", "Treviño"],
    "vasco": ["Echeverría", "Urquidi", "Aguirre", "Elías", "Iturbe", "Zubiría", "Arizmendi", "Larrañaga", "Ibarra"],
    "canarias": ["Perdomo", "Betancourt", "Cabrera", "Hernández"],
    "portugal": ["Pereira", "Leite", "Cardoso", "Fonseca"],
    "cataluna": ["Ferrer", "Puig", "Vidal", "Soler", "Roca", "Pujol", "Serra", "Bosch", "Casals", "Riera", "Font", "Prat"],
    "veneto": ["Lombardi", "Merlo", "Piovesan", "Berra", "Zecchinel", "Mazzocco", "Galeazzi", "Simonetto", "Stramare", "Spada"],
    "irlanda": ["Walsh", "Murphy", "O'Sullivan", "McCarthy", "Barry", "Fitzgerald", "Collins", "Crowley", "Hurley", "O'Brien"],
}
CASTAS = [("Español", 56), ("Española", 0), ("Mestizo", 15), ("Castizo", 5), ("Mulato libre", 6), ("Indio", 9),
          ("Lobo", 3), ("Coyote", 3), ("Morisco", 3)]
MESES = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

personas, familias = {}, []
pool = {}  # (región, sexo) -> [ids] para colapso de pedigrí
hijos = {}  # id -> hijos en el árbol


def ancestros(pid, n):
    out, frente = set(), [pid]
    for _ in range(n):
        sig = []
        for x in frente:
            for par in (personas[x]["padre"], personas[x]["madre"]):
                if par and par not in out:
                    out.add(par)
                    sig.append(par)
        frente = sig
    return out


def demasiado_cerca(pid):
    """¿pid quedaría hermano o primo hermano de alguno de sus cónyuges?"""
    mios = ancestros(pid, 2)
    for h in hijos.get(pid, ()):
        otro = personas[h]["madre"] if personas[h]["padre"] == pid else personas[h]["padre"]
        if otro and mios & (ancestros(otro, 2) | {otro}):
            return True
    return False


def nuevo(nombre, apellidos, sexo, anio, lugar, region, muerte=None, lugar_muerte=None, **extra):
    pid = f"@I{len(personas) + 1}@"
    personas[pid] = dict(id=pid, nombre=nombre, apellidos=apellidos, sexo=sexo, anio=anio, lugar=lugar,
                         region=region, muerte=muerte, lugar_muerte=lugar_muerte, padre=None, madre=None, **extra)
    pool.setdefault((region, sexo), []).append(pid)
    return pid


def nombre(region, sexo):
    clave = {"cataluna": "cat", "veneto": "ita", "irlanda": "irl"}.get(region)
    if clave:
        return R.choice(NOMBRES[clave + ("_h" if sexo == "M" else "_m")])
    n = R.choice(NOM_H if sexo == "M" else NOM_M)
    if R.random() < .3:
        n += " " + R.choice(NOM_H if sexo == "M" else NOM_M)
    return n


def doble(region):
    return region not in ("veneto", "irlanda")


def ascender(pid, profundidad=0):
    """Inventa a los padres de pid según su región y su época."""
    p = personas[pid]
    y, reg = p["anio"], p["region"]
    tope = {"irlanda": 1770, "veneto": 1690, "cataluna": 1620, "sonora": 1560, "nueva_galicia": 1500,
            "portugal": 1480, "canarias": 1480, "vasco": 1440, "castilla": 1400, "andalucia": 1420,
            "extremadura": 1400}.get(reg, 1500)
    if y - 30 < tope or profundidad > 22:
        return
    # cada generación hacia atrás es más difícil de documentar
    muro = 0 if profundidad <= 3 else min(.85, .07 + .032 * (profundidad - 4) + (.12 if y < 1600 else 0))
    ap = p["apellidos"].split(" ")
    for sexo in ("M", "F"):
        if R.random() < muro:
            continue
        rol = "padre" if sexo == "M" else "madre"
        dif = R.randint(24, 40) if sexo == "M" else R.randint(18, 34)
        anio = y - dif
        region = reg
        # inmigrantes y mezclas por época
        if reg in ("nueva_galicia", "sonora") and sexo == "M":
            pr = .34 if anio < 1600 else .14 if anio < 1700 else .05
            if R.random() < pr:
                region = R.choice(["andalucia", "andalucia", "extremadura", "castilla", "vasco", "vasco", "canarias", "portugal"]
                                  if reg == "nueva_galicia" else ["vasco", "vasco", "andalucia", "castilla"])
        # colapso de pedigrí en las comunidades coloniales
        if region in ("nueva_galicia", "sonora") and 1600 < anio < 1790 and R.random() < .22:
            cand = [q for q in pool.get((region, sexo), []) if abs(personas[q]["anio"] - anio) <= 5
                    and q not in (p["padre"], p["madre"]) and personas[q]["anio"] < y - 14]
            R.shuffle(cand)
            for c in cand[:6]:
                p[rol] = c
                if not demasiado_cerca(pid) and not (rol == "madre" and p["padre"] and demasiado_cerca(p["padre"])):
                    hijos.setdefault(c, []).append(pid)
                    break
                p[rol] = None
            if p[rol]:
                continue
        if doble(reg):
            primer = ap[0] if sexo == "M" else (ap[1] if len(ap) > 1 else R.choice(APELLIDOS[region]))
            apellidos = primer + " " + R.choice(APELLIDOS[region]) if doble(region) else primer
        else:
            apellidos = ap[0] if sexo == "M" else R.choice(APELLIDOS[region])
        lugares = REGION[region]
        base = p.get("clave_lugar")
        clave = base if (base in lugares and R.random() < .55) else R.choice(lugares)
        muerte = anio + R.randint(dif + 1, max(dif + 2, 84))
        if R.random() < .015:  # algún error de captura, como en cualquier árbol real
            muerte = y - R.randint(2, 6)
        q = nuevo(nombre(region, sexo), apellidos, sexo, anio, clave, region, muerte=muerte, clave_lugar=clave)
        personas[q]["lugar_muerte"] = clave if region == reg or R.random() < .3 else p.get("clave_lugar")
        p[rol] = q
        hijos.setdefault(q, []).append(pid)
        if region != reg:
            personas[q]["inmigrante"] = True
        ascender(q, profundidad + 1)


# --------------------------------------------------------------- las cuatro ramas recientes (fijas)
def fija(nombre_, apellidos, sexo, anio, clave, region, muerte=None, muerte_clave=None, **extra):
    return nuevo(nombre_, apellidos, sexo, anio, clave, region, muerte, muerte_clave, clave_lugar=clave, **extra)


raiz = fija("Lucía", "Robles Ferrer", "F", 1994, "gdl", "nueva_galicia")
padre = fija("Daniel", "Robles Quintero", "M", 1962, "gdl", "nueva_galicia")
madre = fija("Elena", "Ferrer Lombardi", "F", 1966, "pue", "nueva_galicia")
personas[raiz].update(padre=padre, madre=madre)
ab1 = fija("Ernesto", "Robles Ibarra", "M", 1931, "zac", "nueva_galicia", 2004, "gdl")
ab2 = fija("Rosa", "Quintero Walsh", "F", 1935, "her", "sonora", 2016, "gdl")
ab3 = fija("Jordi", "Ferrer Puig", "M", 1928, "bcn", "cataluna", 2001, "pue",
           nota="Salió de Barcelona en enero de 1939, al terminar la Guerra Civil, y cruzó a pie a Francia. "
                "En junio de ese año llegó a Veracruz en el vapor Sinaia, con más de mil quinientos refugiados "
                "republicanos. Trabajó como tipógrafo en Puebla. (Persona ficticia del ejemplo.)")
ab4 = fija("Giulia", "Lombardi Merlo", "F", 1934, "chi", "veneto", 2019, "pue")
personas[padre].update(padre=ab1, madre=ab2)
personas[madre].update(padre=ab3, madre=ab4)
# Robles (Zacatecas): colonial hasta los conquistadores
ascender(ab1, 2)
# Quintero (Sonora) con madre de familia irlandesa de Arizona
p5 = fija("Arturo", "Quintero Encinas", "M", 1903, "ure", "sonora", 1970, "her")
m5 = fija("Margaret", "Walsh", "F", 1908, "tuc", "irlanda", 1989, "her")
personas[ab2].update(padre=p5, madre=m5)
ascender(p5, 3)
w1 = fija("Michael", "Walsh", "M", 1876, "ski", "irlanda", 1931, "bis",
          nota="Salió de Queenstown hacia Boston en 1883 y trabajó en las minas de cobre de Bisbee, Arizona. "
               "(Persona ficticia del ejemplo.)")
w2 = fija("Bridget", "Collins", "F", 1881, "bos", "irlanda", 1950, "tuc")
personas[m5].update(padre=w1, madre=w2)
ascender(w1, 4)
w3 = fija("Daniel", "Collins", "M", 1850, "ban", "irlanda", 1902, "bos")
w4 = fija("Honora", "Crowley", "F", 1855, "kin", "irlanda", 1920, "bos")
personas[w2].update(padre=w3, madre=w4)
ascender(w3, 5)
ascender(w4, 5)
# Ferrer (Cataluña)
ascender(ab3, 2)
# Lombardi (Véneto → Chipilo, 1882)
l1 = fija("Angelo", "Lombardi", "M", 1902, "chi", "veneto", 1971, "chi")
l2 = fija("Teresa", "Merlo", "F", 1906, "chi", "veneto", 1990, "chi")
personas[ab4].update(padre=l1, madre=l2)
l3 = fija("Bortolo", "Lombardi", "M", 1868, "seg", "veneto", 1931, "chi",
          nota="Llegó a Veracruz en octubre de 1882 con las familias de Segusino que fundaron Chipilo, "
               "al pie del cerro Grande. (Persona ficticia del ejemplo.)")
l4 = fija("Domenica", "Piovesan", "F", 1873, "seg", "veneto", 1940, "chi")
personas[l1].update(padre=l3, madre=l4)
l5 = fija("Giovanni", "Merlo", "M", 1871, "que", "veneto", 1929, "chi")
l6 = fija("Maria", "Zecchinel", "F", 1878, "seg", "veneto", 1950, "chi")
personas[l2].update(padre=l5, madre=l6)
for x in (l3, l4, l5, l6):
    ascender(x, 4)

# --------------------------------------------------------------- detalles: fechas, castas, fuentes, notas, errores
fuentes = ["Registro parroquial de bautismo (ficticio)", "Registro de matrimonio (ficticio)",
           "Padrón de vecinos (ficticio)", "Acta civil (ficticia)", "Lista de pasajeros (ficticia)"]
for pid, p in personas.items():
    y = p["anio"]
    g = 0
    p["fuentes"] = 0 if R.random() < (.08 if y > 1800 else .2 if y > 1600 else .45) else R.randint(1, 3 if y < 1600 else 9)
    if 1640 <= y <= 1810 and p["region"] in ("nueva_galicia", "sonora") and not p.get("inmigrante"):
        c = R.choices([c for c, _ in CASTAS], weights=[w for _, w in CASTAS])[0]
        if c == "Español" and p["sexo"] == "F":
            c = "Española"
        elif p["sexo"] == "F" and c.endswith("o") and c not in ("Mulato libre",):
            c = c[:-1] + "a"
        elif p["sexo"] == "F" and c == "Mulato libre":
            c = "Mulata libre"
        if R.random() < .3:
            p["casta"] = c
    if p.get("inmigrante") and "nota" not in p and R.random() < .35:
        dest = "Zacatecas" if p["region"] in ("andalucia", "extremadura", "castilla", "canarias", "portugal") else "Sonora"
        p["nota"] = (f"Pasó a la Nueva España hacia {p['anio'] + R.randint(18, 26)} y aparece como vecino de {dest} "
                     f"en un padrón posterior. (Persona ficticia del ejemplo.)")
# residencias: los puntos de los inmigrantes cruzan el mar mientras viven
for pid, p in personas.items():
    if p.get("inmigrante") and p.get("lugar_muerte") and p["lugar_muerte"] != p["clave_lugar"]:
        p["eventos"] = [("RESI", p["anio"] + R.randint(19, 25), p["lugar_muerte"])]
personas[ab3]["eventos"] = [("IMMI", 1939, "ver"), ("RESI", 1942, "pue")]
personas[l3]["eventos"] = [("IMMI", 1882, "ver"), ("RESI", 1883, "chi")]
personas[w1]["eventos"] = [("IMMI", 1883, "bos"), ("RESI", 1899, "bis")]
personas[w3]["eventos"] = [("IMMI", 1872, "bos")]
# un par de coordenadas equivocadas, como las que a veces trae un archivo real
errores = {"mty": (42.598, -5.567)}  # "Nuevo Reino de León" ubicado en León, España
mty = fija("Lorenzo", "Treviño Ayala", "M", 1688, "mty", "nueva_galicia", 1741, "zac")
hija = next(q for q, p in personas.items() if p["region"] == "nueva_galicia" and 1712 <= p["anio"] <= 1722
            and p["sexo"] == "F" and not personas[q]["padre"])
personas[hija]["padre"] = mty
personas[mty]["fuentes"] = 3

# --------------------------------------------------------------- escribir GEDCOM
def fecha(y, exacta=True):
    if y is None:
        return None
    if not exacta:
        return f"ABT {y}"
    return f"{R.randint(1, 28)} {R.choice(MESES)} {y}"


def lugar(clave, anio, mapa=True):
    colonial, moderno, la, lo = L[clave]
    texto = colonial if (moderno is None or anio < 1821) else moderno
    out = [f"2 PLAC {texto}"]
    if mapa:
        la, lo = errores.get(clave, (la, lo)) if anio < 1821 else (la, lo)
        out += ["3 MAP", f"4 LATI {'N' if la >= 0 else 'S'}{abs(la):.4f}", f"4 LONG {'E' if lo >= 0 else 'W'}{abs(lo):.4f}"]
    return out


lineas = ["0 HEAD", "1 SOUR atlas-ancestral", "2 NAME Atlas ancestral (familia ficticia de ejemplo)",
          "1 GEDC", "2 VERS 5.5.1", "2 FORM LINEAGE-LINKED", "1 CHAR UTF-8",
          "1 NOTE Todas las personas de este archivo son ficticias."]
fams = {}
for pid, p in personas.items():
    if p["padre"] or p["madre"]:
        k = (p["padre"], p["madre"])
        fams.setdefault(k, []).append(pid)
fid = {k: f"@F{i + 1}@" for i, k in enumerate(fams)}
for i, f in enumerate(fuentes):
    lineas += [f"0 @S{i + 1}@ SOUR", f"1 TITL {f}"]
vivos = {raiz, padre, madre}
for pid, p in personas.items():
    lineas += [f"0 {pid} INDI", f"1 NAME {p['nombre']} /{p['apellidos']}/", f"1 SEX {p['sexo']}"]
    exacta = p["anio"] > 1640 and R.random() < .7 or pid in vivos
    lineas += ["1 BIRT" if p["anio"] > 1600 or R.random() < .5 else "1 CHR",
               f"2 DATE {p['anio'] if pid in vivos else fecha(p['anio'], exacta)}"]
    sin_mapa = (p["region"] == "irlanda" and R.random() < .3) or R.random() < .04
    if R.random() < .03 and p["anio"] < 1700:
        lineas += ["2 PLAC Nueva España" if p["region"] in ("nueva_galicia", "sonora") else "2 PLAC España"]
    else:
        lineas += lugar(p["clave_lugar"], p["anio"], mapa=not sin_mapa)
    if pid not in vivos and p.get("muerte") and p["muerte"] < 2026:
        lineas += ["1 DEAT", f"2 DATE {fecha(p['muerte'], R.random() < .6)}"]
        if p.get("lugar_muerte") and R.random() < .75:
            lineas += lugar(p["lugar_muerte"], p["muerte"], mapa=True)
    for tag, anio_ev, clave_ev in p.get("eventos", []):
        lineas += [f"1 {tag}", f"2 DATE {fecha(anio_ev, False)}"] + lugar(clave_ev, anio_ev)
    if p.get("casta"):
        lineas += [f"1 CAST {p['casta']}"]
    if p.get("nota"):
        lineas += [f"1 NOTE {p['nota']}"]
    for _ in range(p["fuentes"]):
        lineas += [f"1 SOUR @S{R.randint(1, len(fuentes))}@"]
    k = (p["padre"], p["madre"])
    if k in fid:
        lineas += [f"1 FAMC {fid[k]}"]
    for k2, f in fid.items():
        if pid in k2:
            lineas += [f"1 FAMS {f}"]
for k, hijos in fams.items():
    f = fid[k]
    lineas += [f"0 {f} FAM"]
    if k[0]:
        lineas += [f"1 HUSB {k[0]}"]
    if k[1]:
        lineas += [f"1 WIFE {k[1]}"]
    for h in hijos:
        lineas += [f"1 CHIL {h}"]
    mayor = min(personas[h]["anio"] for h in hijos)
    if R.random() < .6 and k[0] and k[0] not in vivos:
        lineas += ["1 MARR", f"2 DATE {fecha(mayor - 1, R.random() < .5)}"]
lineas += ["0 TRLR"]
os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
with open(SALIDA, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lineas) + "\n")
print(f"{len(personas)} personas ficticias, {len(fams)} familias -> {SALIDA}")
