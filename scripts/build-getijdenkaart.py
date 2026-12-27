#!/usr/bin/env python3
"""
Maakt de twee beelden van de getijdenkaart op /regio/eb-en-vloed/ (js/getij-kaart.js):
  images/regio/getijdenkaart.webp         satellietfoto bij laagwater
  images/regio/getijdenkaart-diepte.png   per punt de waterstand waarbij het onderloopt

Bron: Sentinel-2 L2A (Copernicus), tegel 31UCR, via de open bucket sentinel-cogs op AWS.
Elke opname krijgt de waterstand van dat moment uit data/getij-<jaar>.json. Per punt zoeken we de stand
die het beste scheidt tussen de opnames waarop het droog en waarop het nat is.
Pixelwaarde = (stand in meter + 3) / 15 * 255. Land en nooit overstroomd = 12 m. Dieper dan 1,7 m is
altijd zee; het verloop daar is alleen voor de kleur.

Gebruik: pip install numpy rasterio scipy pillow; python3 scripts/build-getijdenkaart.py
Na een update van SCENES: kies onbewolkte opnames, verspreid over laag en hoog water.
"""
import json, math, os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import numpy as np, rasterio
from PIL import Image
from rasterio.windows import from_bounds
from scipy import ndimage

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "images", "regio")
BOUNDS = (383500, 5548500, 408500, 5578500)  # UTM 31N; de plekken in js/getij-kaart.js zijn hierop geplaatst
PHOTO = "S2A_31UCR_20260424_1_L2A"
SCENES = {  # opname: tijdstip (UTC)
    "S2B_31UCR_20260305_0_L2A": "2026-03-05T10:57",
    "S2B_31UCR_20260318_0_L2A": "2026-03-18T11:07",
    "S2A_31UCR_20260322_0_L2A": "2026-03-22T10:57",
    "S2B_31UCR_20260407_0_L2A": "2026-04-07T11:07",
    "S2A_31UCR_20260424_1_L2A": "2026-04-24T11:07",
    "S2A_31UCR_20260501_0_L2A": "2026-05-01T10:57",
    "S2B_31UCR_20260527_0_L2A": "2026-05-27T11:07",
    "S2C_31UCR_20260708_0_L2A": "2026-07-08T10:57",
    "S2C_31UCR_20260711_0_L2A": "2026-07-11T11:07",
    "S2C_31UCR_20260728_0_L2A": "2026-07-28T10:57",
    "S2B_31UCR_20260812_0_L2A": "2026-08-12T10:57",
    "S2A_31UCR_20260812_1_L2A": "2026-08-12T11:07",
    "S2B_31UCR_20261004_0_L2A": "2026-10-04T11:07",
    "S2B_31UCR_20261031_0_L2A": "2026-10-31T10:57",
    "S2A_31UCR_20261031_1_L2A": "2026-10-31T11:07",
}


def url(scene, band):
    d = scene.split("_")[2]
    return f"/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/31/U/CR/{d[:4]}/{int(d[4:6])}/{scene}/{band}.tif"


def read(scene, band, shape, resampling=rasterio.enums.Resampling.nearest):
    with rasterio.open(url(scene, band)) as d:
        return d.read(1, window=from_bounds(*BOUNDS, d.transform), out_shape=shape, resampling=resampling).astype("f4")


def tide(iso):
    t = datetime.fromisoformat(iso + "+00:00").timestamp() / 60
    with open(os.path.join(REPO, "data", f"getij-{iso[:4]}.json")) as f:
        ex = json.load(f)["ex"]
    a, b = next((a, b) for a, b in zip(ex, ex[1:]) if a[0] <= t < b[0])
    return (a[2] + (b[2] - a[2]) * (1 - math.cos(math.pi * (t - a[0]) / (b[0] - a[0]))) / 2) / 10


def wet_and_seen(scene):
    green, nir, swir = (read(scene, b, (1500, 1250)) for b in ("B03", "B08", "B11"))
    return (swir < 700) & (nir < 1500) & (swir < green), green > 0


def flood_level():
    scenes = sorted(SCENES, key=lambda s: tide(SCENES[s]))
    levels = np.array([tide(SCENES[s]) for s in scenes])
    with ThreadPoolExecutor(4) as pool:
        wet, seen = map(np.array, zip(*pool.map(wet_and_seen, scenes)))
    n = len(scenes)
    # k = vanaf welke opname het punt nat is; kies de k met de minste tegenspraak, bij gelijke stand de droogste
    errors = np.array([(wet & seen)[:k].sum(0) + (~wet & seen)[k:].sum(0) for k in range(n + 1)])
    k = n - errors[::-1].argmin(0)
    k = np.where((wet | ~seen).all(0), 0, k)
    H = np.r_[1.6, (levels[1:] + levels[:-1]) / 2, 12][k].astype("f4")
    labels, _ = ndimage.label(k < n)
    H[labels != labels[700, 300]] = 12  # meren en plassen zonder verbinding met zee
    H = ndimage.median_filter(H, 3)
    sea, land = H < 1.7, H > 11
    labels, _ = ndimage.label(~sea)
    sea |= np.bincount(labels.ravel())[labels] < 200  # losse vlekjes op zee (golven, boten)
    H = np.where(sea, 1.6, H)
    land &= ~sea
    weight = ndimage.gaussian_filter((~land).astype("f4"), 1.3)
    smooth = ndimage.gaussian_filter(np.where(land, 0, H), 1.3) / np.maximum(weight, 1e-3)
    H = np.where(land, 12, np.where(sea, np.minimum(smooth, 1.7), smooth))
    far = ndimage.distance_transform_edt(sea)
    return np.where(sea & (far > 1), 1.7 - np.minimum(far / 300, 1) * 4.7, H)


def photo():
    rgb = np.stack([read(PHOTO, b, (2400, 2000), rasterio.enums.Resampling.average) for b in ("B04", "B03", "B02")])
    rgb = ((rgb - np.array([150, 250, 150])[:, None, None]) / 2300).clip(0, 1) ** 0.62
    grey = rgb.mean(0)
    return ((grey + (rgb - grey) * 0.85) * 0.92 + 0.06).clip(0, 1)


if __name__ == "__main__":
    H = flood_level()
    Image.fromarray(((H.clip(-3, 12) + 3) / 15 * 255).round().astype("uint8")).save(os.path.join(OUT, "getijdenkaart-diepte.png"), optimize=True)
    Image.fromarray((photo() * 255).transpose(1, 2, 0).astype("uint8")).save(os.path.join(OUT, "getijdenkaart.webp"), quality=70, method=6)
