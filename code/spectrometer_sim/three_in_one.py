"""Ray simulation of the final design: one DVD at 60 degrees, three detectors.

    lamp -> slit -> lens (f = 150 mm) -> DVD at 60 degrees -> small hole -> detector

    Setup 1: phone at  52.9 degrees, first rainbow    (the whole spectrum)
    Setup 2: phone at  99.5 degrees, second rainbow   (thinner lines)
    Setup 3: USB camera with a 25 mm lens, second rainbow (thinnest lines, a small part at a time)

Run everything:  uv run python code/spectrometer_sim/three_in_one.py        (about a minute)
Run one part:    uv run python code/spectrometer_sim/three_in_one.py widths
Parts:           widths, mistakes, moves, calibration, builds, picture

ray_sim.py is the older and simpler model (v3). This one adds the second rainbow, the curved DVD
grooves, blur and distortion of the phone's lens, and building mistakes.

Directions: x = sideways (the colours spread here), y = up (along the slit), z = along the light.
Lengths are in mm, wavelengths in nm, angles in degrees unless a name ends in _rad.
Nothing here is measured. Dust, stray light, ghost images and photo processing are NOT included.
"""
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")              # one thread per worker is fastest here
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
from scipy.optimize import curve_fit

import ray_sim as rs

# ---------------------------------------------------------------- 1. THE DESIGN
PHONE_FOCAL = rs.PHONE["camera_focal"]                     # 3.88 mm, Galaxy A05s main camera
PHONE_OPENING = PHONE_FOCAL / 1.8                          # f/1.8, so 2.16 mm wide

DESIGN = dict(
    # slit and lens
    slit_width=0.1, slit_height=5.0,
    slit_wedge=0.0,        # 0.5 = half as wide at one end, 1.5 times as wide at the other
    slit_shift=0.0,        # slit moved sideways
    lens=rs.ACHROMAT_150, lens_radius=12.2,
    slit_distance=rs.focus_distance(rs.ACHROMAT_150),      # slit to lens: 145.7, where the light leaves parallel
    focus_error=0.0,       # lens too far from the slit
    lens_shift=0.0,        # lens moved sideways
    # the DVD
    track_nm=740.0, dvd_angle=60.0, lens_to_dvd=45.0,
    dvd_turn=0.0,          # mistake in the 60 degrees
    groove_turn=0.0,       # grooves not parallel to the slit
    groove_radius=51.0,    # the grooves are circles: distance from the middle of the disc
    dvd_bend=0.0,          # 1 / radius of a bent piece
    dvd_waves=0.0,         # small waves in the plastic, in thousandths of a radian
    # the detector
    order=1,               # which rainbow
    detector_angle=52.9,   # direction of the detector, seen from the lamp's straight beam
    detector_turn=0.0, detector_roll=0.0,
    gap=8.0,               # DVD to the hole
    hole=1.5, hole_x=0.0, hole_y=0.0,
    focal=PHONE_FOCAL, pixel=rs.PHONE_PIXEL, pixels=rs.PHONE_PIXELS,
    opening=PHONE_OPENING, opening_behind=2.0,             # the phone's own opening, behind the hole
    blur=3.0,              # blur of the phone's lens in pixels, when its whole opening is used (a guess)
    near=0.0,              # 1 / distance the detector is focused at; 0 = focused very far away
    distortion=0.01,       # the picture's edge is 1 % too far out (a guess)
    rows=0.012,            # only this band of the photo is averaged, up and down from the middle
    straighten=False,      # remove the tilt and curve of the lines in software
)
SETUPS = {
    1: dict(order=1, detector_angle=52.9),
    2: dict(order=2, detector_angle=99.5),
    3: dict(order=2, focal=25.0, pixel=0.003, pixels=1280, gap=15.0, hole=10.4, opening=10.4, opening_behind=0.0,
            blur=2.0, distortion=0.0, straighten=True),    # its angle depends on the colour you look at
}
MERCURY = [404.656, 435.833, 546.074, 576.960, 579.066]    # nm in air: check them on NIST before publishing
NEON = [585.249, 640.225]
GREEN = 546.074


def beam_angle(wavelength, order):
    """Direction of a colour behind the DVD, seen from the straight beam (grating equation)."""
    a = DESIGN["dvd_angle"]
    return a + np.degrees(np.arcsin(order * wavelength / DESIGN["track_nm"] - np.sin(np.radians(a))))


def setup(number, look_at=546.1, **changes):
    d = {**DESIGN, **SETUPS[number]}
    if number == 3:
        d["detector_angle"] = beam_angle(look_at, 2)       # swing the camera to this colour
    return {**d, **changes}


# ---------------------------------------------------------------- 2. FOLLOW THE RAYS
def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def direction(angle):
    """`ahead` points along this angle, `side` points to the right of it."""
    a = np.radians(angle)
    return np.array([np.sin(a), 0, np.cos(a)]), np.array([np.cos(a), 0, -np.sin(a)])


def trace(wavelength, d, aim_x, aim_y, n, rng):
    """Send n rays through a window of the lens. Returns where they went, and which ones got in."""
    # 1. from a random place in the slit to a random place on the lens
    up = rng.uniform(-0.5, 0.5, n)
    slit_z = -(d["slit_distance"] + d["focus_error"])
    start = np.column_stack([rng.uniform(-0.5, 0.5, n) * d["slit_width"] * (1 + 2 * d["slit_wedge"] * up) + d["slit_shift"],
                             up * d["slit_height"], np.full(n, slit_z)])
    target = np.column_stack([rng.uniform(*aim_x, n), rng.uniform(*aim_y, n), np.zeros(n)])
    lens_middle = np.array([d["lens_shift"], 0, 0])
    gets_in = np.hypot(*(target - lens_middle)[:, :2].T) < d["lens_radius"]
    point, ray = rs.through_lens(start - lens_middle, unit(target - start), d["lens"], wavelength)
    point = point + lens_middle

    # 2. to the DVD
    normal, flat = direction(d["dvd_angle"] + d["dvd_turn"])
    up_axis, dvd = np.array([0, 1.0, 0]), np.array([0, 0, d["lens_to_dvd"]])
    point = point + ray * (((dvd - point) @ normal) / (ray @ normal))[:, None]
    along, height = (point - dvd) @ flat, point[:, 1]
    # the grooves are circles, so "across the grooves" is a little different at every point
    across = unit((d["groove_radius"] + along)[:, None] * flat + height[:, None] * up_axis)
    turn = np.radians(d["groove_turn"])
    across = np.cos(turn) * across + np.sin(turn) * np.cross(normal, across)
    surface = unit(normal + flat * (along * d["dvd_bend"])[:, None])                 # a bent piece
    across = unit(across - (across * surface).sum(1, keepdims=True) * surface)

    # 3. the grating kick: order * wavelength / groove distance
    through = (ray * surface).sum(1, keepdims=True)
    sideways = ray - through * surface + d["order"] * wavelength / d["track_nm"] * across
    rest = 1 - (sideways**2).sum(1, keepdims=True)
    gets_in &= rest[:, 0] > 0                              # else this colour can't leave the disc
    ray = sideways + np.sqrt(np.clip(rest, 1e-9, None)) * surface

    # 4. through the hole, then through the detector's own opening
    aimed, _ = direction(d["detector_angle"])
    ahead, side = direction(d["detector_angle"] + d["detector_turn"])
    hole = dvd + aimed * d["gap"]
    miss = point + ray * (((hole - point) @ ahead) / (ray @ ahead))[:, None] - hole
    miss_x, miss_y = miss @ side, miss[:, 1]
    slope_x, slope_y = (ray @ side) / (ray @ ahead), ray[:, 1] / (ray @ ahead)
    gets_in &= (ray @ ahead) > 0
    gets_in &= np.hypot(miss_x - d["hole_x"], miss_y - d["hole_y"]) < d["hole"] / 2
    gets_in &= np.hypot(miss_x + slope_x * d["opening_behind"], miss_y + slope_y * d["opening_behind"]) < d["opening"] / 2
    return target, slope_x - miss_x * d["near"], slope_y - miss_y * d["near"], gets_in


def on_sensor(wavelength, d, n=60_000, seed=0):
    """Rays of one colour on the sensor: sideways and up, in pixels from the middle, and the light."""
    rng = np.random.default_rng(seed)
    r = d["lens_radius"]
    target, _, _, ok = trace(wavelength, d, (-r, r), (-8, 8), 25_000, rng)            # which part of the lens is used?
    if ok.sum() < 5:
        return np.array([]), np.array([]), 0.0
    aim_x, aim_y = [(target[ok, i].min() - 0.3, target[ok, i].max() + 0.3) for i in (0, 1)]
    _, x, y, ok = trace(wavelength, d, aim_x, aim_y, n, rng)
    light = ok.mean() * (aim_x[1] - aim_x[0]) * (aim_y[1] - aim_y[0]) * d["slit_width"]
    x, y = x[ok], y[ok]

    # blur: light passing a hole spreads (wavelength / width), the lens blurs, the plastic has waves
    width = min(d["hole"], d["opening"])
    spread = 0.42 * wavelength * 1e-6 / width / np.cos(np.arctan(x))
    lens_blur = d["blur"] * d["pixel"] / d["focal"] * (width / d["opening"]) ** 2 / 2.355     # assumption: ~ hole size squared
    x = x + rng.normal(0, 1, x.size) * np.sqrt(spread**2 + lens_blur**2 + (d["dvd_waves"] * 1e-3 / 2.355) ** 2)

    roll = np.radians(d["detector_roll"])
    x, y = x * np.cos(roll) + y * np.sin(roll), y * np.cos(roll) - x * np.sin(roll)
    x = x * d["focal"] / d["pixel"]
    x = x * (1 + d["distortion"] * (x / (d["pixels"] / 2)) ** 2)
    return x, y * d["focal"] / d["pixel"], light


def photograph(wavelength, d, n=60_000, seed=0):
    """The same, but only the rows that are averaged later. Returns the place in pixels and the light."""
    x, y, light = on_sensor(wavelength, d, n, seed)
    if not x.size:
        return x, light
    from_middle = y - np.median(y)
    if d["straighten"] and x.size > 200:
        tilt = np.polyfit(from_middle, x, 2)
        x = x - tilt[0] * from_middle**2 - tilt[1] * from_middle
    return x[np.abs(from_middle) < d["rows"] * d["focal"] / d["pixel"]], light


# ---------------------------------------------------------------- 3. MEASURE A LINE
def full_width(x):
    """Full width at half maximum in pixels, with the pixel size included."""
    x = x + np.random.default_rng(1).uniform(-0.5, 0.5, x.size)
    low, high = np.percentile(x, [2, 98])
    margin = 0.5 * (high - low)
    count, edges = np.histogram(x, np.linspace(low - margin, high + margin, 121))
    count = np.convolve(count, np.hanning(9) / np.hanning(9).sum(), "same")
    middle, half = (edges[1:] + edges[:-1]) / 2, count.max() / 2
    above = np.where(count > half)[0]
    first, last = above[0], above[-1]                      # then a straight line between two bins
    left = np.interp(half, [count[first - 1], count[first]], [middle[first - 1], middle[first]])
    right = np.interp(half, [count[last + 1], count[last]], [middle[last + 1], middle[last]])
    return right - left


def nm_per_pixel(wavelength, d):
    thin = {**d, "slit_width": 1e-3}
    a, b = (photograph(wavelength + s, thin, 20_000, 5)[0] for s in (0.5, -0.5))
    return 1 / abs(a.mean() - b.mean()) if a.size and b.size else np.nan


def line_width(wavelength, d, n=120_000):
    """Line width in nm, and the light."""
    x, light = photograph(wavelength, d, n)
    if x.size < 200:
        return np.nan, 0.0
    return full_width(x) * nm_per_pixel(wavelength, d), light


def line_place(wavelength, d, rng=None, photons=None, n=60_000, seed=0):
    """Middle of a line in pixels, from a bell-curve fit. With `photons`: a real, noisy photo."""
    x, _ = photograph(wavelength, d, n, seed)
    if x.size < 200:
        return np.nan
    if photons:
        x = rng.choice(x, photons)
    edges = np.arange(np.floor(np.median(x)) - 14, np.floor(np.median(x)) + 16) - 0.5
    count, middle = np.histogram(x, edges)[0].astype(float), (edges[1:] + edges[:-1]) / 2
    if photons:
        background = max(photons * 0.001, 0.5)
        count += rng.poisson(background, count.size) + rng.normal(0, np.sqrt(background), count.size)
    top = count.argmax()
    part = slice(max(top - 5, 0), top + 6)
    try:
        return curve_fit(rs.hill, middle[part], count[part], p0=[count[top], middle[top], 1.5, 0], maxfev=5000)[0][1]
    except RuntimeError:
        return np.nan


# ---------------------------------------------------------------- 4. CALIBRATE: PIXELS -> NANOMETRES
def grating_curve(p, focal, angle, light, distortion=0.0):
    """Grating equation. The unknowns: focal length in pixels, detector angle, light angle, distortion."""
    p = p * (1 - distortion * (p / 2048) ** 2)
    return np.sin(np.arctan(p / focal) + angle) + light


def step(d):
    return DESIGN["track_nm"] / d["order"]                 # the maker's number, not the simulated disc's


def calibrate(places, known_nm, d, with_distortion=True):
    """Fit the grating equation to known lines. Returns its four numbers."""
    start = [d["focal"] / d["pixel"], np.radians(d["detector_angle"] - d["dvd_angle"]), np.sin(np.radians(d["dvd_angle"]))]
    start += [0.0] if with_distortion else []
    best, _ = curve_fit(lambda p, *q: step(d) * grating_curve(p, *q), np.array(places), np.array(known_nm), p0=start, maxfev=20_000)
    return [*best, 0.0][:4]


def to_nm(places, numbers, d):
    return step(d) * grating_curve(np.asarray(places), *numbers)


def correct_turn(numbers, green_pixel, d):
    """After a knock: turn the phone in the formula until the green mercury line is right again."""
    focal, _, light, distortion = numbers
    place = green_pixel * (1 - distortion * (green_pixel / 2048) ** 2)
    return [focal, np.arcsin(GREEN / step(d) - light) - np.arctan(place / focal), light, distortion]


# ---------------------------------------------------------------- 5. THE EXPERIMENTS
def show(values, digits=2):
    return "  ".join(f"{v:7.{digits}f}" for v in values)


def widths():
    print("\nWIDTHS. How thin is a line, and where does it go?")
    phone = {n: line_width(GREEN, setup(n))[1] for n in (1, 2)}
    for number, colours in ((1, (404.7, 435.8, 546.1, 589.3, 656.3, 700.0)), (2, (404.7, 435.8, 546.1, 589.3, 640.2, 656.3))):
        d = setup(number)
        results = [line_width(w, d) for w in colours]
        print(f"   Setup {number}: phone at {d['detector_angle']} degrees, light at 546 nm = {100 * phone[number] / phone[1]:.0f} % of setup 1")
        print("      colour (nm)       ", show(colours, 1))
        print("      leaves at (deg)   ", show([beam_angle(w, d["order"]) for w in colours], 1))
        print("      line width (nm)   ", show([r[0] for r in results]))
        print("      one pixel (nm)    ", show([nm_per_pixel(w, d) for w in colours], 3))
        print("      light, middle = 1 ", show([r[1] / phone[number] for r in results]))
    print("   Setup 3: USB camera, turned to each colour")
    colours = (435.8, 546.1, 589.3, 640.2)
    for slit in (0.1, 0.05, 0.03):
        print(f"      slit {slit:.2f} mm, width ", show([line_width(w, setup(3, w, slit_width=slit))[0] for w in colours], 3))
    d = setup(3)
    print(f"      one photo covers about {d['pixels'] * nm_per_pixel(546.1, d):.0f} nm")


MISTAKES = {
    "as designed": {}, "slit 0.05 mm": dict(slit_width=0.05), "slit 0.2 mm": dict(slit_width=0.2), "slit 0.3 mm": dict(slit_width=0.3),
    "slit wedge 0.05 to 0.15 mm": dict(slit_wedge=0.5), "lens 5 mm out of focus": dict(focus_error=5), "lens 10 mm out of focus": dict(focus_error=10),
    "DVD angle 3 deg off": dict(dvd_turn=3), "grooves turned 1 deg": dict(groove_turn=1), "grooves turned 3 deg": dict(groove_turn=3),
    "DVD bent, radius 1 m": dict(dvd_bend=1e-3), "DVD bent, radius 0.3 m": dict(dvd_bend=1 / 300), "DVD waves 0.5 mrad": dict(dvd_waves=0.5),
    "no hole plate": dict(hole=3.0), "hole 0.5 mm off": dict(hole_x=0.5), "phone turned 3 deg": dict(detector_turn=3), "phone rolled 2 deg": dict(detector_roll=2),
    "phone focused at 2 m": dict(near=1 / 2000), "phone focused at 0.5 m": dict(near=1 / 500), "phone blur 6 pixels": dict(blur=6),
}


def one_mistake(name):
    return name, [line_width(GREEN, setup(number, **MISTAKES[name])) for number in (1, 2)]


def mistakes(pool):
    print("\nMISTAKES. One thing is built wrong (546 nm)")
    print("   mistake                       setup 1   setup 2   light")
    normal = None
    for name, results in pool.imap(one_mistake, MISTAKES):
        normal = normal or results[1][1]
        print(f"   {name:28s}{results[0][0]:7.2f} nm{results[1][0]:7.2f} nm{100 * results[1][1] / normal:7.0f} %")


MOVES = {
    "phone turns 0.06 deg": dict(detector_turn=0.06), "DVD turns 0.2 deg": dict(dvd_turn=0.2), "lens slips 0.1 mm": dict(lens_shift=0.1),
    "hole moves 0.1 mm": dict(hole_x=0.1), "5 C warmer": dict(track_nm=740 * (1 + 70e-6 * 5)),       # plastic grows 70 millionths per degree
}


def one_move(job):
    name, number = job
    checked = np.array([435.833, 500.0, 589.3, 640.225])
    before, after = setup(number), setup(number, **MOVES[name])
    numbers = calibrate([line_place(w, before, n=100_000) for w in MERCURY + NEON], MERCURY + NEON, before)
    moved = [line_place(w, after, n=100_000) for w in checked]
    better = correct_turn(numbers, line_place(GREEN, after, n=100_000), before)
    return name, number, [np.abs(to_nm(moved, q, before) - checked).max() for q in (numbers, better)]


def moves(pool):
    print("\nMOVES. Something moves after the calibration: biggest error at 436, 500, 589 and 640 nm")
    print("   first number: as it is; second: corrected with the green mercury line")
    results = pool.map(one_move, [(name, number) for name in MOVES for number in (1, 2)], chunksize=1)
    for a, b in zip(results[::2], results[1::2]):
        print(f"   {a[0]:22s} setup 1: {a[2][0]:.2f} -> {a[2][1]:.3f} nm    setup 2: {b[2][0]:.2f} -> {b[2][1]:.3f} nm")


HIDDEN = [500.0, 589.3, 611.0, 656.28]                     # never used in the fit: the honest test
LAMPS = {"mercury only, simple fit": (MERCURY, False), "mercury only, distortion fit": (MERCURY, True),
         "mercury + neon, distortion fit": (MERCURY + NEON, True)}


def one_photo(job):
    number, distortion, seed = job
    rng, d = np.random.default_rng(seed), setup(number, distortion=distortion)
    place = {w: line_place(w, d, rng, 2000, 40_000, seed) for w in MERCURY + NEON + HIDDEN}
    hidden = [place[w] for w in HIDDEN]
    return [to_nm(hidden, calibrate([place[w] for w in lines], lines, d, bent), d) - HIDDEN for lines, bent in LAMPS.values()]


def calibration(pool, repeats=12):
    print("\nCALIBRATION. Error at lines that were not used in the fit (mean, then scatter between photos)")
    for number in (1, 2):
        for distortion in (0.01, 0.03):
            results = np.array(pool.map(one_photo, [(number, distortion, s) for s in range(repeats)], chunksize=1))
            print(f"   Setup {number}, phone lens distortion {100 * distortion:.0f} %      500 nm           589 nm           611 nm           656 nm")
            for i, name in enumerate(LAMPS):
                print(f"      {name:32s}" + "  ".join(f"{m:+.3f} ± {s:.3f}" for m, s in zip(results[:, i].mean(0), results[:, i].std(0))))


# How far off each thing may be. "careful" follows the build steps, "rushed" doesn't.
TOLERANCES = {
    "careful": dict(slit_width=0.02, slit_wedge=0.2, focus_error=3, lens_shift=0.5, dvd_turn=1, groove_turn=1, dvd_bend=1 / 1500, dvd_waves=0.3,
                    hole_x=0.3, hole_y=0.3, detector_turn=1, detector_roll=0.5, near=1 / 3000),
    "rushed": dict(slit_width=0.06, slit_wedge=0.6, focus_error=8, lens_shift=1.5, dvd_turn=3, groove_turn=3, dvd_bend=1 / 500, dvd_waves=0.8,
                   hole_x=0.6, hole_y=0.5, detector_turn=3, detector_roll=2, near=1 / 1000),
}
LATER = {"careful": dict(detector_turn=0.02, lens_shift=0.01, warmer=2), "rushed": dict(detector_turn=0.1, lens_shift=0.06, warmer=8)}


def one_build(job):
    """A spectrometer with random mistakes everywhere, calibrated, then moved a little before the measurement."""
    number, care, seed = job
    rng = np.random.default_rng(1000 + seed)

    def off(limit):
        return float(np.clip(rng.normal(0, limit / 2), -limit, limit))

    built = {key: off(limit) for key, limit in TOLERANCES[care].items()}
    built["slit_width"] += DESIGN["slit_width"]
    built["dvd_waves"], built["near"] = abs(built["dvd_waves"]), abs(built["near"])
    d = setup(number, **built, blur=rng.uniform(2, 6), track_nm=740 + off(3), distortion=rng.uniform(-0.02, 0.02))
    later = {**d, "track_nm": d["track_nm"] * (1 + 70e-6 * off(LATER[care]["warmer"]))}
    for key in ("detector_turn", "lens_shift"):
        later[key] += off(LATER[care][key])

    width = line_width(GREEN, d, 40_000)[0]
    lines, hidden = MERCURY + NEON, np.array([500.0, 589.3, 611.0])
    try:
        numbers = calibrate([line_place(w, d, rng, 1500, 30_000, seed) for w in lines], lines, d)
        numbers = correct_turn(numbers, line_place(GREEN, later, rng, 1500, 30_000, seed), d)
        found = [line_place(w, later, rng, 500, 30_000, seed) for w in hidden]
        error = np.abs(to_nm(found, numbers, d) - hidden).max()
    except (RuntimeError, ValueError):
        error = np.nan
    return width, error


def builds(pool, repeats=60):
    print(f"\nBUILDS. {repeats} spectrometers with all mistakes mixed (mercury + neon, green line correction)")
    print("   setup  build     line width at 546 nm: middle, 9 of 10 below     biggest error at 500, 589, 611 nm: middle, 9 of 10 below")
    for number in (1, 2):
        for care in TOLERANCES:
            results = np.array(pool.map(one_build, [(number, care, s) for s in range(repeats)], chunksize=2))
            (w50, e50), (w90, e90) = np.nanpercentile(results, 50, axis=0), np.nanpercentile(results, 90, axis=0)
            lost = int(np.isnan(results).any(1).sum())
            print(f"   {number:5d}  {care:8s}{w50:14.2f} nm{w90:10.2f} nm{e50:32.3f} nm{e90:10.3f} nm" + (f"   ({lost} lost a lamp line)" if lost else ""))


def picture(pool=None, file=None):
    """The same lamp in setups 1 and 2: mercury, sodium and neon lines, with camera noise."""
    import matplotlib.pyplot as plt
    ink, grey, blue, paper = "#0b0b0b", "#52514e", "#2a78d6", "#fcfcfb"
    lines = {435.833: 0.6, 546.074: 1.0, 576.960: 0.45, 579.066: 0.45, 585.249: 0.35, 588.995: 0.6, 589.592: 0.35, 640.225: 0.4}
    fig, axes = plt.subplots(2, 2, figsize=(11, 6.2), facecolor=paper, width_ratios=(2.4, 1), sharey=True)
    rng = np.random.default_rng(4)
    for row, number in zip(axes, (1, 2)):
        d = setup(number)
        numbers = calibrate([line_place(w, d) for w in MERCURY + NEON], MERCURY + NEON, d)
        edges = np.arange(-d["pixels"] // 2, d["pixels"] // 2 + 1) - 0.5
        count = sum(np.histogram(rng.choice(photograph(w, d)[0], int(6000 * share)), edges)[0] for w, share in lines.items())
        count = count + rng.poisson(6, count.size) + rng.normal(0, 3, count.size)
        nm, count = to_nm((edges[1:] + edges[:-1]) / 2, numbers, d), 100 * count / count.max()
        for ax, limits in zip(row, ((430, 645), (575, 591))):
            ax.set_facecolor(paper)
            inside = (nm > limits[0]) & (nm < limits[1])
            ax.plot(nm[inside], count[inside], color=blue, lw=1.5)
            ax.set_xlim(*limits)
            ax.set_ylim(0, 112)
            ax.spines[["top", "right"]].set_visible(False)
            ax.tick_params(colors=grey)
        row[0].set_title(f"Setup {number}: {'first' if number == 1 else 'second'} rainbow, lines about {line_width(GREEN, d)[0]:.1f} nm wide", loc="left", color=ink)
        row[1].set_title("Close-up", loc="left", color=ink)
        row[0].set_ylabel("Brightness, highest = 100", color=grey)
    for x, name in ((578.0, "mercury\n577.0 and 579.1"), (585.25, "neon\n585.2"), (589.3, "sodium\n589.0 and 589.6")):
        axes[1, 1].annotate(name, (x, 88), ha="center", va="bottom", fontsize=8, color=ink)
    for ax in axes[1]:
        ax.set_xlabel("Wavelength (nm)", color=grey)
    fig.suptitle("SIMULATED, not measured: the same light in both phone setups", x=0.065, ha="left", color=ink, fontsize=13)
    fig.tight_layout()
    file = file or Path(__file__).resolve().parents[2] / "media" / "selected" / "simulated-spectrum.png"
    fig.savefig(file, dpi=150)
    plt.close(fig)
    print(f"\nPICTURE saved: {file.name}")


# ---------------------------------------------------------------- 6. START
if __name__ == "__main__":
    parts = {"widths": lambda pool: widths(), "mistakes": mistakes, "moves": moves, "calibration": calibration, "builds": builds, "picture": picture}
    chosen = sys.argv[1:] or list(parts)
    unknown = [name for name in chosen if name not in parts]
    if unknown:
        sys.exit(f"Unknown part: {', '.join(unknown)}. Choose from: {', '.join(parts)}")
    with Pool() as workers:
        for name in chosen:
            parts[name](workers)
