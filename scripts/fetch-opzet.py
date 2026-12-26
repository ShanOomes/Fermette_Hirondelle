#!/usr/bin/env python3
"""
Weer bij de ingang van de Baie de Somme, en wat dat met het water doet.

Bron: Météo-France via data.gouv.fr (Licence Ouverte 2.0), per uur tot ruim vier dagen vooruit:
  - stormvloedmodel HYCOM2D: hoeveel wind en luchtdruk samen het water hoger (+) of lager (-)
    zetten dan het gewone getij;
  - weermodel ARPEGE 0,1 graad: wind op 10 meter en luchtdruk op zeeniveau.

Gebruik:
  pip install eccodes
  python3 scripts/fetch-opzet.py nieuw.json [vorig.json]
Schrijft {"v":1,"run":"<ISO-tijd>","t0":<minuten sinds 1970 UTC>,"cm":[per uur],
          "weer":[[minuten sinds 1970 UTC, km/u, richting in graden, hPa], ...]}
Uit vorig.json komen de uren van de afgelopen dag, zodat vandaag compleet blijft.

Draait vier keer per dag via .github/workflows/sync-opzet.yml.
"""
import collections, datetime as dt, json, os, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

import eccodes

API = "https://www.data.gouv.fr/api/1/datasets/"
SURGE = API + "donnees-de-modele-de-surcote-oceanique-hycom2d-warp-resolution-0-04deg/"
WEATHER = API + "donnees-modele-arpege-resolution-0-1deg/"
POINT = (50.25, 1.50)  # roosterpunt bij Le Hourdel, zie BAY in build-getij.py
SURGE_NOW = 192        # parameterNumber van de opzet op dat moment (193/194 zijn maxima)
MIN_HOURS = 48
KEEP_HOURS = 30        # zoveel uur geschiedenis blijft bewaard
# De ARPEGE-bestanden zijn 75 MB; wind en luchtdruk staan vooraan.
HEAD_BYTES = 19_000_000
FIELDS = ("10si", "10wdir", "prmsl")


def get(url, last_byte=None):
    req = urllib.request.Request(url, headers={"Range": f"bytes=0-{last_byte}"} if last_byte else {})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)


def messages(grib):
    """Alle complete GRIB2-berichten in deze bytes."""
    pos = 0
    while pos + 16 <= len(grib):
        size = int.from_bytes(grib[pos + 8:pos + 16], "big")
        if grib[pos:pos + 4] != b"GRIB" or pos + size > len(grib):
            return
        msg = eccodes.codes_new_from_message(grib[pos:pos + size])
        try:
            yield msg
        finally:
            eccodes.codes_release(msg)
        pos += size


def at_point(msg, low, high):
    value = eccodes.codes_grib_find_nearest(msg, *POINT)[0].value
    if not low < value < high:
        raise ValueError(f"onwaarschijnlijke waarde: {value}")
    return value


def minutes(run):
    return int(dt.datetime.fromisoformat(run.replace("Z", "+00:00")).timestamp() // 60)


def files(dataset, pattern):
    """{run: {eerste uur: url}}"""
    runs = collections.defaultdict(dict)
    for res in json.loads(get(dataset))["resources"]:
        m = re.search(pattern, res["url"])
        if m:
            runs[m[2]][int(m[1])] = res["url"]
    return runs


def surge():
    """Nieuwste run waarvan de eerste twee dagen compleet zijn; tijdens het uploaden staan er twee door elkaar."""
    runs = files(SURGE, r"__SP1__(\d{3})H__(\d{4}-\d\d-\d\dT\d\d:00:00Z)\.grib2$")
    for run in sorted(runs, reverse=True):
        hours = 0
        while hours in runs[run]:
            hours += 1
        if hours >= MIN_HOURS:
            break
    else:
        sys.exit("Geen complete run gevonden.")

    def cm(url):
        for msg in messages(get(url)):
            if eccodes.codes_get(msg, "parameterNumber") == SURGE_NOW:
                return round(at_point(msg, -3, 4) * 100)
        raise ValueError("geen opzet in " + url)

    with ThreadPoolExecutor(8) as pool:
        values = list(pool.map(cm, (runs[run][h] for h in range(hours))))
    return run, {minutes(run) + 60 * h: v for h, v in enumerate(values)}


def weather():
    """Per uur [km/u, richting, hPa]. Nieuwere runs gaan voor."""
    runs = files(WEATHER, r"arpege__01__SP1__(\d{3})H\d{3}H__(\d{4}-\d\d-\d\dT\d\d:00:00Z)\.grib2$")
    hours = collections.defaultdict(dict)

    def read(job):
        run, url = job
        return run, [
            (int(eccodes.codes_get(msg, "stepRange")), name, at_point(msg, -1, 120_000))
            for msg in messages(get(url, HEAD_BYTES))
            if (name := eccodes.codes_get(msg, "shortName")) in FIELDS
        ]

    with ThreadPoolExecutor(4) as pool:
        for run, rows in pool.map(read, [(run, url) for run in sorted(runs) for url in runs[run].values()]):
            for step, name, value in rows:
                hours[minutes(run) + 60 * step][name] = value
    out = {
        t: [round(v["10si"] * 3.6), round(v["10wdir"]) % 360, round(v["prmsl"] / 100)]
        for t, v in hours.items() if len(v) == len(FIELDS)
    }
    if len(out) < MIN_HOURS or not all(900 < v[2] < 1070 for v in out.values()):
        sys.exit(f"Weerbericht niet compleet: {len(out)} uur.")
    return out


def main(out, previous=None):
    run, cm = surge()
    wx = weather()
    start = minutes(run)
    if previous and os.path.exists(previous):
        old = json.load(open(previous))
        cm = {old["t0"] + 60 * i: v for i, v in enumerate(old["cm"])} | cm
        wx = {t: v for t, *v in old.get("weer", [])} | wx
    # Terug tot KEEP_HOURS, zolang er geen gat in zit
    t0 = start
    while t0 - 60 in cm and start - t0 < KEEP_HOURS * 60:
        t0 -= 60
    last = max(cm)
    data = {
        "v": 1, "src": "Météo-France HYCOM2D en ARPEGE, Licence Ouverte 2.0", "run": run, "t0": t0,
        "cm": [cm[t] for t in range(t0, last + 1, 60)],
        "weer": [[t, *wx[t]] for t in sorted(wx) if t >= start - KEEP_HOURS * 60],
    }
    with open(out, "w") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(run, len(data["cm"]), "uur water,", len(data["weer"]), "uur weer, opzet", min(data["cm"]), "tot", max(data["cm"]), "cm")


if __name__ == "__main__":
    main(*sys.argv[1:3])
