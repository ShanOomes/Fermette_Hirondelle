#!/usr/bin/env python3
"""
Maakt de twee beelden van de getijdenkaart op /regio/eb-en-vloed/ (js/getij-kaart.js):
  images/regio/getijdenkaart.webp         satellietfoto bij laagwater
  images/regio/getijdenkaart-diepte.png   per punt de waterstand waarbij het onderloopt
en houdt in data/getijdenkaart.json bij welke opnames zijn gebruikt.

Bron: Sentinel-2 L2A (Copernicus), tegel 31UCR, via de open bucket sentinel-cogs op AWS.
Elke opname krijgt de waterstand van dat moment uit data/getij-<jaar>.json. Per punt zoeken we de stand
die het beste scheidt tussen de opnames waarop het droog en waarop het nat is.
Pixelwaarde = (stand in meter + 3) / 15 * 255. Land en nooit overstroomd = 12 m. Dieper dan 1,7 m is
altijd zee; het verloop daar is alleen voor de kleur.

Jaarlijkse verversing (oktober). De eerste stap verandert niets aan de site:
  pip install numpy rasterio scipy pillow
  python3 scripts/build-getijdenkaart.py nieuw /tmp/kaart      zoekt de heldere opnames van de laatste 12 maanden,
                                                               maakt een nieuwe kaart in /tmp/kaart, met
                                                               vergelijking.png (oud, nieuw, verschil) en controles
  python3 scripts/build-getijdenkaart.py plaats /tmp/kaart     zet hem in de site, pas na akkoord van de eigenaar.
                                                               Draai daarna scripts/build-regio.py
"""
import json, math, os, re, shutil, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
import numpy as np, rasterio
from PIL import Image, ImageDraw, ImageFont
from rasterio.windows import from_bounds
from scipy import ndimage

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(REPO, "images", "regio")
META = os.path.join(REPO, "data", "getijdenkaart.json")
FILES = {"getijdenkaart.webp": IMAGES, "getijdenkaart-diepte.png": IMAGES, "getijdenkaart.json": os.path.dirname(META)}
BOUNDS = (383500, 5548500, 408500, 5578500)  # UTM 31N; de plekken in js/getij-kaart.js zijn hierop geplaatst
BUCKET = "https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
CLOUD = [3, 8, 9, 10]  # klassen in SCL: wolkenschaduw, wolken, sluierbewolking


def folder(scene):
    d = scene.split("_")[2]
    return f"{BUCKET}sentinel-s2-l2a-cogs/31/U/CR/{d[:4]}/{int(d[4:6])}/{scene}/"


def url(scene, band):
    return f"/vsicurl/{folder(scene)}{band}.tif"


def read(scene, band, shape, resampling=rasterio.enums.Resampling.nearest):
    with rasterio.open(url(scene, band)) as d:
        return d.read(1, window=from_bounds(*BOUNDS, d.transform), out_shape=shape, resampling=resampling).astype("f4")


def tide(iso):
    t = datetime.fromisoformat(iso + "+00:00").timestamp() / 60
    with open(os.path.join(REPO, "data", f"getij-{iso[:4]}.json")) as f:
        ex = json.load(f)["ex"]
    a, b = next((a, b) for a, b in zip(ex, ex[1:]) if a[0] <= t < b[0])  # tijd in UTC
    return (a[2] + (b[2] - a[2]) * (1 - math.cos(math.pi * (t - a[0]) / (b[0] - a[0]))) / 2) / 10


def wet_and_seen(scene):
    green, nir, swir = (read(scene, b, (1500, 1250)) for b in ("B03", "B08", "B11"))
    return (swir < 700) & (nir < 1500) & (swir < green), green > 0


def fetch(address):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(address, timeout=40) as r:
                return r.read().decode()
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)


def find_scenes(until):
    """Heldere opnames van de 12 maanden voor until, verspreid over de waterstanden: {opname: tijdstip}"""
    months = [((until.year * 12 + until.month - 1 - i) // 12, (until.year * 12 + until.month - 1 - i) % 12 + 1) for i in range(12)]
    months = [m for m in months if os.path.exists(os.path.join(REPO, "data", f"getij-{m[0]}.json"))]

    def names(m):
        return re.findall(r"S2[A-Z]_31UCR_\d+_\d_L2A(?=/</Prefix>)", fetch(f"{BUCKET}?list-type=2&delimiter=/&prefix=sentinel-s2-l2a-cogs/31/U/CR/{m[0]}/{m[1]}/"))

    def check(scene):
        try:
            p = json.loads(fetch(folder(scene) + scene + ".json"))["properties"]
            if p["eo:cloud_cover"] > 40:
                return None
            scl = read(scene, "SCL", (300, 250))
            seen = scl > 0
            if seen.mean() < 0.65:
                return None
            return scene, p["datetime"][:16], float(np.isin(scl, CLOUD)[seen].mean()), float(seen.mean())
        except Exception as e:  # een kapotte opname slaan we over
            print("overgeslagen", scene, e)

    with ThreadPoolExecutor(12) as pool:
        scenes = [s for m in pool.map(names, months) for s in m]
        good = [c for c in pool.map(check, scenes) if c and c[2] < 0.01]
    good.sort(key=lambda c: c[2])
    chosen, bins = {}, {}
    for scene, when, _, _ in good:  # hoogstens twee per halve meter, de helderste eerst
        b = int(tide(when) / 0.5)
        if bins.get(b, 0) < 2:
            bins[b] = bins.get(b, 0) + 1
            chosen[scene] = when
    print(f"{len(scenes)} opnames, {len(good)} helder, {len(chosen)} gekozen")
    low = [c for c in good if c[3] > 0.999 and tide(c[1]) < 3.3]
    return chosen, (low[0][0] if low else None)


def load_scenes(scenes):
    with ThreadPoolExecutor(4) as pool:
        return dict(zip(scenes, pool.map(wet_and_seen, scenes)))


def flood_level(times, masks):
    """Geeft de kaart en per opname het deel van het getijdengebied dat de andere opnames tegenspreekt."""
    scenes = sorted(times, key=lambda s: tide(times[s]))
    levels = np.array([tide(times[s]) for s in scenes])
    wet, seen = (np.array([masks[s][i] for s in scenes]) for i in (0, 1))
    n = len(scenes)
    # k = vanaf welke opname het punt nat is; kies de k met de minste tegenspraak, bij gelijke stand de droogste
    errors = np.array([(wet & seen)[:k].sum(0) + (~wet & seen)[k:].sum(0) for k in range(n + 1)])
    k = n - errors[::-1].argmin(0)
    k = np.where((wet | ~seen).all(0), 0, k)
    H = np.r_[1.6, (levels[1:] + levels[:-1]) / 2, 12][k].astype("f4")
    zone = (k > 0) & (k < n)
    clash = {s: float(((wet[i] != (i >= k)) & seen[i] & zone).sum() / max(1, (seen[i] & zone).sum())) for i, s in enumerate(scenes)}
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
    return np.where(sea & (far > 1), 1.7 - np.minimum(far / 300, 1) * 4.7, H), clash


def photo(scene):
    rgb = np.stack([read(scene, b, (2400, 2000), rasterio.enums.Resampling.average) for b in ("B04", "B03", "B02")])
    rgb = ((rgb - np.array([150, 250, 150])[:, None, None]) / 2300).clip(0, 1) ** 0.62
    grey = rgb.mean(0)
    return ((grey + (rgb - grey) * 0.85) * 0.92 + 0.06).clip(0, 1)


def as_level(path):
    return np.array(Image.open(path)).astype("f4") / 255 * 15 - 3


def compare(old, new, old_photo, new_photo, path):
    """Oud, nieuw en verschil van de baai, bij drie waterstanden."""
    r = (slice(430, 1000), slice(400, 1130))
    pic = [np.array(Image.open(p).convert("RGB").resize((1250, 1500), Image.BILINEAR)).astype("f4")[r] for p in (old_photo, new_photo)]
    font = ImageFont.load_default(24)
    sheet = Image.new("RGB", (730 * 3, 610 * 3), "white")
    for row, (name, level) in enumerate((("laagwater", 2.5), ("half tij", 5.5), ("bijna hoogwater", 8.0))):
        dry = [(h[r] > level) for h in (old, new)]
        tiles = [np.where(d[..., None], p, p * 0.2 + np.array([47, 98, 116]) * 0.8) for d, p in zip(dry, pic)]
        diff = pic[1] * 0.35 + 150
        diff[dry[0] & ~dry[1]] = (200, 40, 30)
        diff[~dry[0] & dry[1]] = (235, 170, 20)
        for col, (tile, title) in enumerate(zip(tiles + [diff], ("oud", "nieuw", "rood: nu water, geel: nu droog"))):
            sheet.paste(Image.fromarray(tile.clip(0, 255).astype("uint8")), (730 * col, 610 * row + 40))
            ImageDraw.Draw(sheet).text((730 * col + 8, 610 * row + 6), f"{name}, {title}", fill="black", font=font)
    sheet.save(path)


def build(out, until):
    os.makedirs(out, exist_ok=True)
    times, low = find_scenes(until)
    masks = load_scenes(times)
    H, clash = flood_level(times, masks)
    bad = [s for s, c in clash.items() if c > 0.1]  # nevel, natte plaat of storm: niet te vertrouwen
    if bad:
        print("weggelaten, spreekt de rest tegen:", {s: round(clash[s], 3) for s in bad})
        times = {s: t for s, t in times.items() if s not in bad}
        H, clash = flood_level(times, masks)
    levels = sorted(tide(t) for t in times.values())
    Image.fromarray(((H.clip(-3, 12) + 3) / 15 * 255).round().astype("uint8")).save(os.path.join(out, "getijdenkaart-diepte.png"), optimize=True)
    problems = []
    if low in times:
        Image.fromarray((photo(low) * 255).transpose(1, 2, 0).astype("uint8")).save(os.path.join(out, "getijdenkaart.webp"), quality=70, method=6)
    else:
        low = json.load(open(META))["foto"]
        shutil.copy(os.path.join(IMAGES, "getijdenkaart.webp"), out)
        problems.append("geen heldere laagwaterfoto van het hele gebied: de oude foto is gebleven")
    with open(os.path.join(out, "getijdenkaart.json"), "w") as f:
        json.dump({"foto": low, "opnames": dict(sorted(times.items(), key=lambda x: x[1]))}, f, indent=1)

    old, new = as_level(os.path.join(IMAGES, "getijdenkaart-diepte.png")), as_level(os.path.join(out, "getijdenkaart-diepte.png"))
    zone = ((old > 1.7) & (old < 11)) | ((new > 1.7) & (new < 11))
    moved = {l: float(((old > l) != (new > l))[zone].mean()) for l in (2.5, 5.5, 8.0)}
    compare(old, new, os.path.join(IMAGES, "getijdenkaart.webp"), os.path.join(out, "getijdenkaart.webp"), os.path.join(out, "vergelijking.png"))
    gap = max(b - a for a, b in zip(levels, levels[1:]))
    for wrong, text in ((len(times) < 10, f"maar {len(times)} bruikbare opnames (minstens 10)"), (levels[0] > 3, "geen opname bij echt laagwater"),
                        (levels[-1] < 8.3, "geen opname bij hoogwater"), (gap > 1.7, f"gat van {gap:.1f} m tussen twee waterstanden"),
                        (max(moved.values()) > 0.25, "meer dan een kwart van de zandplaten is veranderd: waarschijnlijk een fout")):
        if wrong:
            problems.append(text)
    print(f"{len(times)} opnames, waterstand {levels[0]:.1f} tot {levels[-1]:.1f} m, grootste gat {gap:.1f} m, foto {low}")
    print("tegenspraak per opname:", {s[9:]: round(c, 3) for s, c in clash.items()})
    print("veranderd deel van het getijdengebied:", ", ".join(f"{100 * v:.0f}% bij {l} m" for l, v in moved.items()))
    print("LET OP: " + "; ".join(problems) if problems else "Controles in orde")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "nieuw":
        build(sys.argv[2], date.today())
    elif len(sys.argv) == 3 and sys.argv[1] == "plaats":
        for name, target in FILES.items():
            shutil.copy(os.path.join(sys.argv[2], name), target)
    else:
        sys.exit(__doc__)
