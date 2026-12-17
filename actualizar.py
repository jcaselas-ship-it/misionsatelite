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


if __name__ == "__main__":
    main()
