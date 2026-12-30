"""Simulated DNG photos of the 3-in-1 spectrometer (setups 1 and 2), to test spectrum.html before anything is built.

Run:  uv run python code/spectrum_app/make_test_photos.py        (about 170 MB, not in git)
Photos go to media/raw/simulated/setup-1 and setup-2.

The place, width, tilt and curve of every line come from three_in_one.py, built a bit wrong on purpose.
Invented, not measured: colour filters, lamp shapes, brightness, noise. Never use these as results.
"""
import struct
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "spectrometer_sim"))
import three_in_one as sim                                   # noqa: E402  (first: it also limits numpy's threads)
import numpy as np                                           # noqa: E402
from scipy.interpolate import CubicSpline                    # noqa: E402

OUT = HERE.parents[1] / "media" / "raw" / "simulated"
WIDTH, HEIGHT = sim.DESIGN["pixels"], 400                    # a strip of the photo is enough
BLACK, WHITE, READ_NOISE, FULL = 64, 1023, 3.0, 6000         # FULL = electrons in a full pixel
FINE = 4                                                     # sub-pixels per pixel
RANGE = {1: (400, 700), 2: (400, 660)}                       # colours that reach the phone, in nm

# Small building mistakes. The app doesn't know them: it has to find the right wavelengths anyway.
MISTAKES = dict(focus_error=3, lens_shift=0.4, dvd_turn=0.8, groove_turn=0.6, detector_turn=0.7, detector_roll=0.3,
                hole_x=0.2, track_nm=741.5, distortion=0.012, dvd_waves=0.2)
NM = np.arange(395, 720, 0.02)


# ---------------------------------------------------------------- 1. LIGHT SOURCES (brightness for each nm)
def bump(centre, width_nm, height):
    return height * np.exp(-((NM - centre) ** 2) / (2 * (width_nm / 2.355) ** 2))


def bulb(kelvin=2700):
    curve = 1 / (NM**5 * (np.exp(1.438777e7 / (NM * kelvin)) - 1))
    return curve / curve.max()


def lamp():
    """Fluorescent lamp: sharp mercury lines (true values) + wide lines of the coating (rough values)."""
    light = np.full(NM.size, 0.004)
    for nm, height in ((404.656, 7), (435.833, 26), (546.074, 40), (576.960, 6), (579.066, 6)):
        light += bump(nm, 0.03, height * 10)
    for nm, width, height in ((487.7, 6, .12), (542.4, 2.5, .9), (584.5, 5, .10), (588, 4, .12), (593.5, 4, .15),
                              (599.5, 4, .12), (611.5, 2.5, 1.1), (631, 5, .15), (650, 4, .05), (687.7, 5, .05)):
        light += bump(nm, width, height)
    return light


def daylight():
    light = bulb(5800)
    for nm, width, depth in ((430.8, 1.0, .6), (486.13, .25, .75), (517.0, 1.2, .55), (527.0, .3, .6),
                             (588.995, .08, .9), (589.592, .07, .9), (656.28, .3, .8), (686.9, 1.2, .8)):
        light *= 1 - bump(nm, width, depth)
    return light


SOURCES = {     # name: (light, brightest pixel, number of photos); "same" = same exposure as the photo before
    "dark": (np.zeros(NM.size), 0, 3),
    "lamp": (lamp(), 0.85, 4),
    "lamp-moved": (lamp(), 0.85, 1),                         # the phone turned by 0.06 degrees
    "daylight": (daylight(), 0.8, 4),
    "bulb": (bulb(), 0.8, 3),
    "bulb-dye": (bulb() * 10 ** -(bump(520, 60, 0.6)), "same", 3),   # absorbance 0.6 at 520 nm
    "led-red": (bump(630, 18, 1), 0.7, 1),
    "neon": (0.002 + sum(bump(nm, .02, k) for nm, k in ((585.249, 1.5), (614.306, 1), (640.225, 2), (650.653, 1))), 0.7, 3),
    "sodium": (0.002 + bump(588.995, .02, 2) + bump(589.592, .02, 1), 0.7, 3),
}


# ---------------------------------------------------------------- 2. THE INSTRUMENT (from the ray simulation)
def measure_instrument(number, **changes):
    """Pixel and light of every colour, and how a line is tilted, curved, blurred and cut off along its height."""
    d = sim.setup(number, **{**MISTAKES, **changes})
    some = np.linspace(*RANGE[number], 53)
    rays = [sim.on_sensor(w, d, 60_000) for w in some]
    pixels, heights, light = (np.array(v) for v in zip(*[(x.mean(), y.mean(), light) for x, y, light in rays]))
    x_of, drift = CubicSpline(some[::2], pixels[::2]), np.polynomial.Polynomial.fit(some, heights, 3)
    x, y, _ = sim.on_sensor(546.1, d, 400_000)
    middle = y.mean()
    bend = np.polyfit(y - middle, x, 2)                      # tilt and curve of the line
    blur = x - np.polyval(bend, y - middle)
    off = blur.mean() + np.polyval(bend, y - middle).mean() - bend[2]          # so the rows together stand at x_of
    bend[2] = -off
    edges = np.arange(-15, 15 + 1 / FINE, 1 / FINE) - 0.5 / FINE
    shape = np.histogram(blur, edges)[0].astype(float)
    rows = np.histogram(y - middle, np.arange(-HEIGHT // 2, HEIGHT // 2 + 1))[0].astype(float)
    rows = np.convolve(rows, np.ones(5) / 5, "same")
    misses = np.abs(x_of(some) - pixels)[1::2].max()          # checked at the colours in between
    return x_of, bend, shape / shape.sum(), rows / rows.max(), drift, np.interp(NM, some, light / light.max(), 0, 0), misses


def colour_filters(nm):
    def hill(centre, width):
        return np.exp(-((nm - centre) ** 2) / (2 * width**2))
    end = 1 / (1 + np.exp((nm - 680) / 6))                   # the phone blocks infrared
    return {"R": (0.03 + 0.85 * hill(600, 38) + 0.05 * hill(430, 20)) * end,
            "G": (0.04 + 1.00 * hill(533, 38)) * end, "B": (0.03 + 0.90 * hill(455, 28)) * end}


def picture(light, instrument):
    """The picture without noise: every second pixel sees another colour (R G / G B), like a real phone."""
    x_of, bend, shape, rows, drift, arrives, _ = instrument
    light = light * arrives                                  # some colours lose light at the hole
    photo = np.zeros((HEIGHT, WIDTH))
    middle_row = HEIGHT / 2 + drift(NM)
    base = np.where(arrives > 0, (x_of(NM) + WIDTH / 2 + 0.5) * FINE, -1e6)
    filters = colour_filters(NM)
    for r in range(HEIGHT):
        dy = r - middle_row
        share = np.interp(dy, np.arange(HEIGHT) - HEIGHT / 2 + 0.5, rows, 0, 0)
        if share.max() < 1e-3:
            continue
        place = base + np.polyval(bend, dy) * FINE
        for keep, c in enumerate(("RG", "GB")[r % 2]):
            fine = np.histogram(place, np.arange(WIDTH * FINE + 1), weights=light * filters[c] * share)[0]
            photo[r, keep::2] = np.convolve(fine, shape, "same").reshape(WIDTH, FINE).sum(axis=1)[keep::2]
    return photo


def expose(photo, rng):
    """Add camera noise and turn electrons into raw numbers."""
    electrons = rng.poisson(photo + 2) + rng.normal(0, READ_NOISE, photo.shape)
    return np.clip(np.round(BLACK + electrons * (WHITE - BLACK) / FULL), 0, WHITE).astype("<u2")


# ---------------------------------------------------------------- 3. THE DNG FILE
def write_dng(path, photo, seconds, iso, in_sub_folder):
    """A small uncompressed DNG. Phones put the raw picture first or behind a preview: test both."""
    h, w = photo.shape

    def folder(tags, start):
        """One TIFF folder: a list of (tag, type, values)."""
        kinds = {1: "B", 2: "s", 3: "H", 4: "I", 5: "II"}
        body, extra = b"", b""
        extra_at = start + 2 + 12 * len(tags) + 4
        for tag, kind, values in sorted(tags):
            data = values if kind == 2 else b"".join(
                struct.pack("<" + kinds[kind], *(v if kind == 5 else (v,))) for v in values)
            count = len(values)
            if len(data) > 4:
                body += struct.pack("<HHII", tag, kind, count, extra_at + len(extra))
                extra += data + b"\0" * (len(data) % 2)
            else:
                body += struct.pack("<HHI", tag, kind, count) + data.ljust(4, b"\0")
        return struct.pack("<H", len(tags)) + body + struct.pack("<I", 0) + extra

    raw = [(254, 4, [0]), (256, 4, [w]), (257, 4, [h]), (258, 3, [16]), (259, 3, [1]), (262, 3, [32803]),
           (277, 3, [1]), (278, 4, [h]), (279, 4, [w * h * 2]), (33421, 3, [2, 2]), (33422, 1, [0, 1, 1, 2]),
           (50714, 5, [(BLACK, 1)] * 4), (50713, 3, [2, 2]), (50717, 4, [WHITE])]
    info = [(271, 2, b"SIMULATED\0"), (272, 2, b"not a real photo\0"), (50706, 1, [1, 4, 0, 0]),
            (33434, 5, [(round(seconds * 1000), 1000)]), (34855, 3, [iso])]
    pixels_at = 4096
    raw.append((273, 4, [pixels_at]))
    if in_sub_folder:
        preview = info + [(254, 4, [1]), (256, 4, [1]), (257, 4, [1]), (258, 3, [8, 8, 8]), (259, 3, [1]),
                          (262, 3, [2]), (273, 4, [4000]), (277, 3, [3]), (278, 4, [1]), (279, 4, [3]),
                          (330, 4, [2048])]
        head = folder(preview, 8).ljust(2040, b"\0") + folder(raw, 2048)
    else:
        head = folder(raw + info, 8)
    path.write_bytes((b"II*\0" + struct.pack("<I", 8) + head).ljust(pixels_at, b"\0") + photo.tobytes())


def make_all(number):
    folder = OUT / f"setup-{number}"
    folder.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(6 + number)
    normal, moved = measure_instrument(number), measure_instrument(number, detector_turn=MISTAKES["detector_turn"] + 0.06)
    lines = [f"Setup {number}: the smooth curve through the rays is right to {normal[-1]:.3f} px"]
    for name, (light, top, count) in SOURCES.items():
        clean = picture(light, moved if name == "lamp-moved" else normal)
        if top != "same":
            exposure = top * FULL / max(clean.max(), 1e-9)
        for i in range(1, count + 1):
            photo = expose(clean * exposure, rng)
            write_dng(folder / f"{name}_{i}.dng", photo, 0.05, 50, in_sub_folder=i % 2 == 0)
        lines.append(f"   {name}: {count} photo(s), brightest pixel {photo.max()} of {WHITE}")
    return "\n".join(lines)


if __name__ == "__main__":
    with Pool(2) as workers:
        print(*workers.imap(make_all, RANGE), sep="\n")
    print("Saved in media/raw/simulated")
