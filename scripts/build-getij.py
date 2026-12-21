#!/usr/bin/env python3
"""
Getijdenmodel voor de ingang van de Baie de Somme.

Bron: uurlijkse, door de Shom gevalideerde waterstanden van de peilmeters
Dieppe (24) en Boulogne-sur-Mer (111), REFMAR — http://dx.doi.org/10.17183/REFMAR#RONIM
(Licence Ouverte / Etalab 2.0).

Werkwijze: harmonische analyse (UTide) per peilmeter, constituenten interpoleren
naar de ingang van de baai (gewogen naar afstand), en daaruit hoog- en
laagwatertijden voorspellen. Indicatief (ongeveer ±15 min), niet voor navigatie.

Gebruik:
  pip install utide pandas numpy
  python3 scripts/build-getij.py data/refmar-dieppe-boulogne-2024.json 2026 2030
Schrijft data/getij-<jaar>.json  ->  {"v":1,"ex":[[minuten_sinds_1970_UTC, 1=hoog/0=laag, hoogte_dm], ...]}
"""
import copy, json, math, os, sys, warnings
import numpy as np, pandas as pd, utide
warnings.filterwarnings("ignore")

STATIONS = {"dieppe": (49.929, 1.084), "boulogne": (50.727, 1.578)}
BAY = (50.23, 1.50)  # ingang Baie de Somme (bij Le Hourdel / boei AT-SO)


def dist(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    return 2 * 6371 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))


def solve(rows):
    df = pd.DataFrame(rows, columns=["t", "h"])
    df["t"] = pd.to_datetime(df["t"], format="%Y/%m/%d %H:%M:%S")
    df = df.drop_duplicates("t").sort_values("t")
    return utide.solve(df["t"].values, df["h"].values, lat=50.4, method="ols", conf_int="none", verbose=False)


def interpolate(cd, cb, w):
    names = [n for n in cd.name if n in set(cb.name)]
    i_d = {n: i for i, n in enumerate(cd.name)}
    i_b = {n: i for i, n in enumerate(cb.name)}
    c = copy.deepcopy(cd)
    A, G = [], []
    for n in names:
        a1, g1, a2, g2 = cd.A[i_d[n]], cd.g[i_d[n]], cb.A[i_b[n]], cb.g[i_b[n]]
        dg = ((g2 - g1 + 180) % 360) - 180
        A.append(w * a1 + (1 - w) * a2)
        G.append((g1 + (1 - w) * dg) % 360)
    c.name, c.A, c.g = np.array(names), np.array(A), np.array(G)
    c.mean = w * cd.mean + (1 - w) * cb.mean
    c.aux.frq = np.array([cd.aux.frq[i_d[n]] for n in names])
    c.aux.lind = np.array([cd.aux.lind[i_d[n]] for n in names])
    return c


def extremes(coef, year):
    t = pd.date_range(f"{year - 1}-12-31 12:00", f"{year + 1}-01-01 12:00", freq="5min")
    h = utide.reconstruct(t.values, coef, verbose=False).h
    out = []
    for i in range(1, len(h) - 1):
        hi = h[i] > h[i - 1] and h[i] >= h[i + 1]
        lo = h[i] < h[i - 1] and h[i] <= h[i + 1]
        if hi or lo:
            out.append([int(t[i].value // 60_000_000_000), 1 if hi else 0, int(round(h[i] * 10))])
    return out


if __name__ == "__main__":
    src, y0, y1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    raw = json.load(open(src))
    cd, cb = solve(raw["dieppe"]), solve(raw["boulogne"])
    dD, dB = dist(BAY, STATIONS["dieppe"]), dist(BAY, STATIONS["boulogne"])
    coef = interpolate(cd, cb, dB / (dD + dB))
    outdir = os.path.join(os.path.dirname(os.path.abspath(src)))
    for y in range(y0, y1 + 1):
        ex = extremes(coef, y)
        path = os.path.join(outdir, f"getij-{y}.json")
        json.dump({"v": 1, "src": "REFMAR (Shom) Dieppe+Boulogne, Licence Ouverte 2.0", "ex": ex}, open(path, "w"), separators=(",", ":"))
        print(path, len(ex), "getijden")
