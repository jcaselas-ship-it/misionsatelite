"""Descarga de CelesTrak las órbitas de los satélites de la página y las guarda en datos.json.

Si algo falla, no toca datos.json: la página sigue con los datos del día anterior.
"""
import json, os, sys, time, urllib.request

BASE = "https://celestrak.org/NORAD/elements/gp.php?FORMAT=json&"
# ISS (siempre la primera), Tiangong, Hubble, NOAA 20, Metop-C
FIJOS = (25544, 48274, 20580, 43013, 43689)
NUM_GPS = 4
CAMPOS = ("OBJECT_NAME", "EPOCH", "MEAN_MOTION", "ECCENTRICITY", "INCLINATION",
          "RA_OF_ASC_NODE", "ARG_OF_PERICENTER", "MEAN_ANOMALY", "NORAD_CAT_ID")


def leer(q, intentos=3):
    peticion = urllib.request.Request(BASE + q, headers={"User-Agent": "mision-satelite (GitHub Actions)"})
    for i in range(intentos):
        try:
            with urllib.request.urlopen(peticion, timeout=60) as r:
                texto = r.read().decode("utf-8")
            try:
                datos = json.loads(texto)
            except ValueError:  # CelesTrak responde con texto, p. ej. "No GP data found"
                print(f"Aviso: {q} -> {texto[:80]!r}")
                return []
            return [d for d in datos if all(c in d for c in CAMPOS)]
        except Exception as e:
            print(f"Intento {i + 1} fallido para {q}: {e}")
            time.sleep(10 * (i + 1))
    return []


# Capas de puntos: grupos de CelesTrak en formato TLE (3 líneas por satélite, ocupa menos que JSON)
CAPAS = {
    "capas.json": {"brillantes": ["visual"], "navegacion": ["gnss"], "tiempo": ["weather", "science"]},
    "starlink.json": {"starlink": ["starlink"]},
}


def leer_tle(grupo, intentos=3):
    peticion = urllib.request.Request(f"https://celestrak.org/NORAD/elements/gp.php?GROUP={grupo}&FORMAT=tle",
                                      headers={"User-Agent": "mision-satelite (GitHub Actions)"})
    for i in range(intentos):
        try:
            with urllib.request.urlopen(peticion, timeout=120) as r:
                lineas = [l.rstrip() for l in r.read().decode("utf-8").splitlines() if l.strip()]
            sats = [[lineas[k].strip(), lineas[k + 1], lineas[k + 2]] for k in range(0, len(lineas) - 2, 3)
                    if lineas[k + 1].startswith("1 ") and lineas[k + 2].startswith("2 ")]
            if sats:
                return sats
            print(f"Aviso: grupo {grupo} vacío o con formato raro: {lineas[:1]}")
            return None
        except Exception as e:
            print(f"Intento {i + 1} fallido para el grupo {grupo}: {e}")
            time.sleep(10 * (i + 1))
    return None


def actualizar_capas():
    for archivo, capas in CAPAS.items():
        try:
            with open(archivo, encoding="utf-8") as f:
                anterior = json.load(f).get("grupos", {})
        except Exception:
            anterior = {}
        grupos = {}
        for capa, nombres in capas.items():
            sats, vistos, ok = [], set(), True
            for g in nombres:
                lote = leer_tle(g)
                if lote is None:
                    ok = False
                    break
                for s in lote:
                    if s[1][2:7] not in vistos:  # número de catálogo, sin repetir
                        vistos.add(s[1][2:7])
                        sats.append(s)
            # Si falla la descarga, se conserva la capa del día anterior
            grupos[capa] = sats if ok else anterior.get(capa, [])
            print(f"{capa}: {len(grupos[capa])} satélites" + ("" if ok else " (datos anteriores)"))
        temporal = archivo + ".tmp"
        with open(temporal, "w", encoding="utf-8") as f:
            json.dump({"generado": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "grupos": grupos},
                      f, ensure_ascii=False, separators=(",", ":"))
        os.replace(temporal, archivo)


def main():
    datos = []
    for n in FIJOS:
        datos += leer(f"CATNR={n}")
    if not datos or datos[0]["NORAD_CAT_ID"] != 25544:
        sys.exit("No se pudo descargar la ISS; se conserva datos.json")
    # Siempre los mismos GPS (los de número de catálogo más bajo) para que la lista no baile cada día
    gps = sorted(leer("GROUP=gps-ops"), key=lambda d: d["NORAD_CAT_ID"])[:NUM_GPS]
    datos += gps
    temporal = "datos.json.tmp"
    with open(temporal, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False)
    os.replace(temporal, "datos.json")
    print(f"Guardados {len(datos)} satélites")
    actualizar_capas()


if __name__ == "__main__":
    main()
