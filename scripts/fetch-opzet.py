#!/usr/bin/env python3
"""
Weersinvloed op het water bij de ingang van de Baie de Somme.

Bron: Météo-France, stormvloedmodel HYCOM2D (aangedreven door ARPEGE), via data.gouv.fr
(Licence Ouverte 2.0). Per uur tot ruim vier dagen vooruit: hoeveel meter wind en luchtdruk
het water hoger (+) of lager (-) zetten dan het gewone getij.

Gebruik:
  pip install eccodes
  python3 scripts/fetch-opzet.py opzet.json
Schrijft {"v":1,"run":"<ISO-tijd>","t0":<minuten sinds 1970 UTC>,"cm":[per uur]}

Draait vier keer per dag via .github/workflows/sync-opzet.yml.
"""
import datetime as dt, json, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

import eccodes

DATASET = "https://www.data.gouv.fr/api/1/datasets/donnees-de-modele-de-surcote-oceanique-hycom2d-warp-resolution-0-04deg/"
POINT = (50.25, 1.50)  # roosterpunt bij Le Hourdel, zie BAY in build-getij.py
SURGE_NOW = 192        # parameterNumber van de opzet op dat moment (193/194 zijn maxima)
MIN_HOURS = 48


def get(url):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return r.read()
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)


def surge_cm(grib):
    """Opzet in cm op POINT uit één GRIB-bestand."""
    pos = 0
    while pos < len(grib):
        size = int.from_bytes(grib[pos + 8:pos + 16], "big")
        msg = eccodes.codes_new_from_message(grib[pos:pos + size])
        try:
            if eccodes.codes_get(msg, "parameterNumber") == SURGE_NOW:
                value = eccodes.codes_grib_find_nearest(msg, *POINT)[0].value
                if not -3 < value < 4:
                    raise ValueError(f"onwaarschijnlijke opzet: {value}")
                return round(value * 100)
        finally:
            eccodes.codes_release(msg)
        pos += size
    raise ValueError("geen opzet in dit bestand")


def main(out):
    runs = {}
    for res in json.loads(get(DATASET))["resources"]:
        m = re.search(r"__SP1__(\d{3})H__(\d{4}-\d\d-\d\dT\d\d:00:00Z)\.grib2$", res["url"])
        if m:
            runs.setdefault(m[2], {})[int(m[1])] = res["url"]

    # Nieuwste run waarvan de eerste twee dagen compleet zijn; tijdens het uploaden staan er twee door elkaar.
    for run in sorted(runs, reverse=True):
        hours = 0
        while hours in runs[run]:
            hours += 1
        if hours >= MIN_HOURS:
            break
    else:
        sys.exit("Geen complete run gevonden.")

    with ThreadPoolExecutor(8) as pool:
        files = list(pool.map(get, (runs[run][h] for h in range(hours))))
    cm = [surge_cm(f) for f in files]
    t0 = int(dt.datetime.fromisoformat(run.replace("Z", "+00:00")).timestamp() // 60)
    with open(out, "w") as f:
        json.dump({"v": 1, "src": "Météo-France HYCOM2D, Licence Ouverte 2.0", "run": run, "t0": t0, "cm": cm}, f, ensure_ascii=False, separators=(",", ":"))
    print(run, hours, "uur, van", min(cm), "tot", max(cm), "cm")


if __name__ == "__main__":
    main(sys.argv[1])
