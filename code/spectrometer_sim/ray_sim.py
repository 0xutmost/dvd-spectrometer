"""Ray simulation of the v3 DVD spectrometer: slit -> lens -> DVD grating -> camera.

This is the older model: only the first rainbow, and straight grooves. The final design is in three_in_one.py,
which takes the lenses, the glass and the phone from this file.

Run everything:      python ray_sim.py
Run one experiment:  python ray_sim.py 2

Directions: x = sideways (the colours spread here), y = up (along the slit), z = forward.
Lengths are in mm, wavelengths in nm.
"""
import sys

import matplotlib
matplotlib.use("Agg")                       # save pictures to a file, open no window
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit
from scipy.signal import find_peaks

# ---------------------------------------------------------------- 1. THE PARTS
# Glass: measured constants of the Sellmeier formula (refractive index for each colour)
GLASS = {
    "BK7": ([1.03961212, 0.231792344, 1.01046945], [0.00600069867, 0.0200179144, 103.560653]),
    "SF5": ([1.46141885, 0.247713019, 0.949995832], [0.0111826126, 0.0508594669, 112.041888]),
}
# A lens = its surfaces in order: (radius of the curve, thickness after it, what comes after it)
MAGNIFIER = [(103.0, 4.0, "BK7"), (-103.0, 0.0, "air")]
# Both achromats use the radii of the Thorlabs AC254-100-A and AC254-150-A, flatter side to the slit
ACHROMAT = [(128.2, 2.5, "SF5"), (45.7, 4.0, "BK7"), (-62.8, 0.0, "air")]          # f = 100 mm
ACHROMAT_150 = [(197.7, 2.2, "SF5"), (66.7, 5.7, "BK7"), (-91.6, 0.0, "air")]      # f = 150 mm

DESIGN = dict(
    lens=ACHROMAT,
    lens_radius=12.5,      # a 25 mm wide lens
    lens_error=0.0,        # how far the lens is from its perfect place
    slit_width=0.1,
    slit_height=5.0,
    track_nm=740.0,        # DVD track spacing
    track_rotation=0.0,    # degrees: tracks not parallel to the slit
    grating_tilt=0.0,      # degrees: grating not square to the light
    camera_angle=52.0,     # degrees
    camera_distance=8.0,   # grating to camera opening
    opening=2.0,           # diameter of the camera opening
    camera_focal=4.0,
    slit_distance=None,    # slit to lens; None = the perfect place for this lens
    camera_focus=np.inf,   # distance the camera is focused at; inf = very far away
    camera_blur=0.0,       # mm on the sensor; 0 = a perfect camera lens
)
NO_LENS = []               # no surfaces, so the light goes straight on
PIXEL = 0.003              # 3 micrometres
N_PIXELS = 1920

# My phone: Samsung Galaxy A05s, main camera at 1x (check with exiftool on one of my own photos)
PHONE = dict(camera_focal=3.88, opening=3.88 / 1.8)        # f = 3.88 mm, f/1.8
PHONE_PIXEL = 0.00128      # 1.28 micrometres in the normal 12 MP mode
PHONE_PIXELS = 4096        # pixels along the long side of the photo


# ---------------------------------------------------------------- 2. THE ONE RULE FOR BENDING LIGHT
def bend(direction, normal, index_ratio=1.0, kick=0.0):
    """Split the ray into a part along the surface and a part through it.
    Glass:   the along part is multiplied by n1/n2 (Snell's law).
    Grating: the along part gets an extra kick, wavelength / track spacing."""
    through = (direction * normal).sum(axis=1, keepdims=True)
    along = (direction - through * normal) * index_ratio + kick
    rest = 1 - (along**2).sum(axis=1, keepdims=True)       # the arrow must keep length 1
    return along + np.sqrt(np.clip(rest, 0, None)) * normal


# ---------------------------------------------------------------- 3. THE LENS
def refractive_index(material, wavelength):
    if material == "air":
        return 1.0
    b, c = GLASS[material]
    w2 = (wavelength / 1000) ** 2                          # the formula uses micrometres
    return np.sqrt(1 + sum(bi * w2 / (w2 - ci) for bi, ci in zip(b, c)))


def through_lens(point, direction, lens, wavelength):
    z, before = 0.0, "air"
    for radius, thickness, after in lens:
        centre = np.array([0, 0, z + radius])
        # where does the straight ray meet the ball-shaped surface? (a quadratic equation)
        to_point = point - centre
        b = (direction * to_point).sum(axis=1)
        root = np.sqrt(b**2 - (to_point**2).sum(axis=1) + radius**2)
        distance = -b - np.sign(radius) * root
        point = point + direction * distance[:, None]
        normal = (centre - point) / radius                 # points forward
        ratio = refractive_index(before, wavelength) / refractive_index(after, wavelength)
        direction = bend(direction, normal, index_ratio=ratio)
        z, before = z + thickness, after
    return point, direction


def focus_distance(lens, wavelength=546.1):
    """Slit distance that makes this colour leave the lens parallel (found by halving the range)."""
    near, far = 60.0, 400.0
    for _ in range(50):
        middle = (near + far) / 2
        ray = np.array([[1.0, 0, middle]]) / np.hypot(1, middle)
        _, out = through_lens(np.array([[0.0, 0, -middle]]), ray, lens, wavelength)
        near, far = (middle, far) if out[0, 0] > 0 else (near, middle)
    return middle


# ---------------------------------------------------------------- 4. FOLLOW MANY RAYS
def slit_place(d):
    """Distance from the slit to the lens."""
    return d["slit_distance"] or focus_distance(d["lens"]) + d["lens_error"]


def trace(wavelength, d, aim, n, rng):
    """Send n rays to the lens area `aim`. Returns lens points, sensor x and y, and who got in."""
    slit_z = -slit_place(d)
    start = np.column_stack([rng.uniform(-0.5, 0.5, n) * d["slit_width"],
                             rng.uniform(-0.5, 0.5, n) * d["slit_height"],
                             np.full(n, slit_z)])
    target = np.column_stack([rng.uniform(*aim[0], n), rng.uniform(*aim[1], n), np.zeros(n)])
    direction = target - start
    direction /= np.linalg.norm(direction, axis=1, keepdims=True)
    gets_in = np.hypot(target[:, 0], target[:, 1]) < d["lens_radius"]

    point, direction = through_lens(start, direction, d["lens"], wavelength)

    # grating, 25 mm behind the lens
    tilt, turn = np.radians(d["grating_tilt"]), np.radians(d["track_rotation"])
    normal = np.array([np.sin(tilt), 0, np.cos(tilt)])
    flat = np.array([np.cos(tilt), 0, -np.sin(tilt)])
    across_tracks = np.cos(turn) * flat + np.sin(turn) * np.array([0, 1, 0])
    centre = np.array([0, 0, 25.0])
    point = point + direction * (((centre - point) @ normal) / (direction @ normal))[:, None]
    direction = bend(direction, normal, kick=wavelength / d["track_nm"] * across_tracks)

    # camera: does the ray go through the opening?
    a = np.radians(d["camera_angle"])
    forward = np.array([np.sin(a), 0, np.cos(a)])
    side = np.array([np.cos(a), 0, -np.sin(a)])
    opening = centre + forward * d["camera_distance"]
    at_camera = point + direction * (((opening - point) @ forward) / (direction @ forward))[:, None]
    miss = at_camera - opening
    gets_in &= np.hypot(miss @ side, miss[:, 1]) < d["opening"] / 2

    # perfect camera lens: angle -> position, plus the small blur of light passing a hole
    slope_x = (direction @ side) / (direction @ forward)
    slope_y = direction[:, 1] / (direction @ forward)
    blur = np.hypot(0.42 * wavelength * 1e-6 / d["opening"], d["camera_blur"] / 2.355 / d["camera_focal"])
    slope_x = slope_x + rng.normal(0, blur, n)
    # camera focused on something near: the sensor sits a little further back
    near = 1 / d["camera_focus"]                           # 0 when focused very far away
    sensor = d["camera_focal"] / (1 - d["camera_focal"] * near)
    slope_x, slope_y = slope_x - (miss @ side) * near, slope_y - miss[:, 1] * near
    return target, sensor * slope_x, sensor * slope_y, gets_in


def shoot(wavelength, n=100_000, seed=0, **changes):
    """Rays of one colour. Returns their sensor positions and the share of lens light that got in."""
    d = {**DESIGN, **changes}
    rng = np.random.default_rng(seed)
    r = d["lens_radius"]
    # a quick first try finds the useful part of the lens, then all rays are sent there
    target, _, _, ok = trace(wavelength, d, [(-r, r), (-r, r)], 40_000, rng)
    if ok.sum() < 5:
        return np.array([]), np.array([]), 0.0
    aim = [(target[ok, i].min() - 0.3, target[ok, i].max() + 0.3) for i in (0, 1)]
    _, x, y, ok = trace(wavelength, d, aim, n, rng)
    area = (aim[0][1] - aim[0][0]) * (aim[1][1] - aim[1][0])
    return x[ok], y[ok], ok.mean() * area / (np.pi * r**2)


# ---------------------------------------------------------------- 5. HELPERS
def formula_position(wavelength):
    """The hand formula, only used to check the simulation and to turn mm into nm."""
    angle = np.arcsin(wavelength / DESIGN["track_nm"]) - np.radians(DESIGN["camera_angle"])
    return DESIGN["camera_focal"] * np.tan(angle)


def line_width_mm(x):
    """Full width at half maximum, on the sensor."""
    low, high = np.percentile(x, [1, 99])
    margin = 0.3 * (high - low)
    count, edges = np.histogram(x, np.linspace(low - margin, high + margin, 80))
    count = np.convolve(count, np.ones(5) / 5, "same")
    above = np.where(count > count.max() / 2)[0]
    return (above[-1] - above[0] + 1) * (edges[1] - edges[0])


def line_width_nm(x, wavelength):
    return line_width_mm(x) / (formula_position(wavelength + 0.5) - formula_position(wavelength - 0.5))


def exit_angle(wavelength, angle):
    """Grating equation: light comes in at `angle`, at which angle does this colour leave?"""
    return np.degrees(np.arcsin(wavelength / DESIGN["track_nm"] - np.sin(np.radians(angle))))


def steep_setup(angle, **changes):
    """Light hits the disc at `angle`; the camera looks at the middle of 400-700 nm."""
    middle = (exit_angle(400, angle) + exit_angle(700, angle)) / 2
    return dict(grating_tilt=angle, camera_angle=angle + middle, **changes)


def place(wavelength, **setup):
    """Where a very thin line of this colour lands on the sensor (mm)."""
    return shoot(wavelength, **{**setup, "slit_width": 1e-4, "slit_height": 0.01})[0].mean()


def mm_per_nm(wavelength, **setup):
    return place(wavelength + 0.5, **setup) - place(wavelength - 0.5, **setup)


def light_caught(share, **setup):
    """A wider slit gives more light, a slit further away gives less."""
    d = {**DESIGN, **setup}
    return share * d["slit_width"] / slit_place(d) ** 2


# ---------------------------------------------------------------- 6. FAKE MEASUREMENT AND ANALYSIS
LINES = np.array([404.7, 435.8, 486.1, 546.1, 577.0, 579.1, 589.3, 656.3])
HIDDEN = 589.3


def fake_spectrum(rays, rng, photons=4000):
    """Count rays on each pixel, then add background light and camera noise."""
    edges = (np.arange(N_PIXELS + 1) - N_PIXELS / 2) * PIXEL
    spectrum = sum(np.histogram(rng.choice(x, photons), edges)[0] for x in rays)
    return spectrum + rng.poisson(3, N_PIXELS) + rng.normal(0, 3, N_PIXELS)


def hill(x, height, centre, sigma, floor):
    return height * np.exp(-((x - centre) ** 2) / (2 * sigma**2)) + floor


def find_lines(spectrum):
    """The analysis: it sees only the spectrum, never the true values."""
    peaks, _ = find_peaks(spectrum, height=300, distance=4)
    centres = []
    for p in peaks:
        x = np.arange(p - 3, p + 4)
        best, _ = curve_fit(hill, x, spectrum[x], p0=[spectrum[p], p, 1, 0], maxfev=5000)
        centres.append(best[1])
    return np.array(centres)


def grating_curve(pixel, track, focal, angle):
    return track * np.sin(np.arctan(pixel / focal) + angle)


def calibrate(pixels, known_nm, method):
    """Returns a function: pixel -> nm."""
    p = pixels - N_PIXELS / 2
    if method == "grating equation":
        best, _ = curve_fit(grating_curve, p, known_nm, p0=[740, 1333, 0.9], maxfev=20000)
        return (lambda q: grating_curve(q - N_PIXELS / 2, *best)), best[0]
    fit = np.polyfit(p / 500, known_nm, {"quadratic": 2, "cubic": 3}[method])
    return (lambda q: np.polyval(fit, (q - N_PIXELS / 2) / 500)), None


def tilted_curve(pixel, focal, angle, incoming):
    """Grating equation for a tilted disc: `incoming` is the extra number for the angle of the light."""
    return 740 * (np.sin(np.arctan(pixel / focal) + angle) + incoming)


def calibrate_tilted(pixels, known_nm, angle):
    """Like calibrate, but the light may hit the disc at an angle. Returns a function: pixel -> nm."""
    middle = np.radians((exit_angle(400, angle) + exit_angle(700, angle)) / 2)
    guess = [PHONE["camera_focal"] / PHONE_PIXEL, middle, np.sin(np.radians(angle))]
    best, _ = curve_fit(tilted_curve, pixels, known_nm, p0=guess, maxfev=20000)
    return lambda q: tilted_curve(q, *best)


# ---------------------------------------------------------------- 7. THE EXPERIMENTS
def experiment_0():
    print("\n0. CHECK: do the rays land where the hand formula says? (camera pixels)")
    for w in (435.8, 546.1, 656.3):
        x, _, _ = shoot(w, slit_width=1e-4, slit_height=0.01)
        print(f"   {w} nm: rays {x.mean() / PIXEL:8.2f}   formula {formula_position(w) / PIXEL:8.2f}")


def experiment_1():
    print("\n1. How far can the camera be from the grating? (light, 546 nm at 6 mm = 100)")
    colours = (404.7, 546.1, 656.3, 700.0)
    print("   distance " + "".join(f"{w:>9.0f}nm" for w in colours))
    full = shoot(546.1, camera_distance=6)[2]
    for s in (6, 8, 10, 12, 15, 25):
        light = [100 * shoot(w, camera_distance=s)[2] / full for w in colours]
        print(f"   {s:5d} mm " + "".join(f"{v:11.0f}" for v in light))


def experiment_2():
    print("\n2. Magnifier or achromat? (line width in nm, slit 0.1 mm)")
    for name, lens in (("magnifier", MAGNIFIER), ("achromat", ACHROMAT)):
        widths = [line_width_nm(shoot(w, lens=lens)[0], w) for w in (435.8, 546.1, 656.3)]
        print(f"   {name:10s}" + "".join(f"{v:7.2f}" for v in widths) + "   at 436, 546, 656 nm")


def experiment_3():
    print("\n3. How exact must I build? (line width at 546 nm)")
    for name, changes in (("perfect", {}), ("lens 1 mm off", {"lens_error": 1}),
                          ("lens 3 mm off", {"lens_error": 3}), ("tracks turned 1 deg", {"track_rotation": 1}),
                          ("tracks turned 4 deg", {"track_rotation": 4})):
        print(f"   {name:20s}{line_width_nm(shoot(546.1, **changes)[0], 546.1):6.2f} nm")


def experiment_4(repeats=30):
    print(f"\n4. Full fake measurement: how wrong is the hidden line ({HIDDEN} nm)?")
    built_badly = dict(lens_error=0.7, track_rotation=0.6, grating_tilt=1.3)
    rng = np.random.default_rng(3)
    known = LINES != HIDDEN
    for name, lens in (("magnifier", MAGNIFIER), ("achromat", ACHROMAT)):
        rays = []
        for w in LINES:
            x, y, _ = shoot(w, n=150_000, lens=lens, **built_badly)
            rays.append(x[np.abs(y) < 0.02])               # only the middle rows of the photo
        errors = {"quadratic": [], "cubic": [], "grating equation": []}
        for _ in range(repeats):
            spectrum = fake_spectrum(rays, rng)
            pixels = find_lines(spectrum)
            if len(pixels) != len(LINES):
                raise RuntimeError(f"found {len(pixels)} lines, expected {len(LINES)}")
            for method in errors:
                to_nm, track = calibrate(pixels[known], LINES[known], method)
                errors[method].append(to_nm(pixels[~known])[0] - HIDDEN)
        print(f"   {name}")
        for method, e in errors.items():
            print(f"      {method:17s}{np.mean(e):+7.3f} nm, scatter {np.std(e):.3f} nm")
        print(f"      track spacing from the fit: {track:.0f} nm (true value: 740)")
    draw(spectrum)


def experiment_5():
    print("\n5. Shopping list lens: f = 100 or 150 mm? (546 nm)")
    pixel_nm = PIXEL / (formula_position(546.6) - formula_position(545.6))
    print("   lens        slit   slit to lens   line width          light")
    for name, lens in (("100 mm", ACHROMAT), ("150 mm", ACHROMAT_150)):
        for slit in (0.1, 0.15):
            x, _, share = shoot(546.1, lens=lens, slit_width=slit)
            width, distance = line_width_nm(x, 546.1), focus_distance(lens)
            # a wider slit gives more light, a lens further away catches less of it
            light = share * slit / distance**2
            first = light if (name, slit) == ("100 mm", 0.1) else first
            print(f"   {name}   {slit:5.2f}   {distance:9.1f} mm   {width:.2f} nm = {width / pixel_nm:.1f} px   {light / first:5.2f}")


def experiment_6():
    print("\n6. SEARCH: which setup shows the finest detail? (546 nm)")
    results = []
    for lens_name, lens in (("100 mm", ACHROMAT), ("150 mm", ACHROMAT_150)):
        for slit in (0.05, 0.10, 0.15):
            x, _, share = shoot(546.1, lens=lens, slit_width=slit)
            width = line_width_nm(x, 546.1)
            light = share * slit / focus_distance(lens) ** 2
            for camera_focal in (4, 6, 8, 10):
                zoom = camera_focal / DESIGN["camera_focal"]      # a longer camera lens makes everything bigger
                edge = max(abs(formula_position(400)), abs(formula_position(700))) * zoom
                if edge > N_PIXELS * PIXEL / 2:
                    continue                                       # rule 1: 400-700 nm must fit
                pixel_nm = PIXEL / (formula_position(546.6) - formula_position(545.6)) / zoom
                detail = max(width, 2 * pixel_nm)                  # rule 2: a line needs 2 pixels
                results.append((round(detail, 1), -light, detail, lens_name, slit, camera_focal, light))
    results.sort()                                                 # finest detail first, then most light
    brightest = max(r[-1] for r in results)
    print("   detail     collimator   slit      camera lens   light")
    for _, _, detail, lens_name, slit, camera_focal, light in results[:8]:
        print(f"   {detail:.2f} nm    {lens_name}      {slit:.2f} mm   {camera_focal:2d} mm      {100 * light / brightest:7.0f} %")


def experiment_7():
    normal = light_caught(shoot(546.1)[2])                 # the v3 design = 100 % light

    print("\n7a. ANGLE TEST: at which angle should light hit the disc? (slit 0.1 mm, camera lens 8 mm)")
    print("   angle   line width   light   a disc turn of 0.06 deg moves 546 nm by")
    for angle in (0, 10, 21.6, 35, 47.6, 60):
        setup = steep_setup(angle, camera_focal=8.0)
        x, _, share = shoot(546.1, **setup)
        scale = mm_per_nm(546.1, **setup)
        turned = {**setup, "grating_tilt": angle + 0.06}   # the disc turns, the camera stays
        move = (place(546.1, **turned) - place(546.1, **setup)) / scale
        print(f"   {angle:5.1f}   {line_width_mm(x) / scale:7.2f} nm   {100 * light_caught(share, **setup) / normal:4.0f} %   {move:+7.2f} nm")

    print("\n7b. CARD BOX of 2006: no lens, slit 75 mm from the disc")
    print("   angle    slit      camera focus   line width at 436, 546, 656 nm    light")
    for angle, slit in ((75.7, 0.5), (75.7, 0.3), (0, 0.3)):
        # without a lens the light seems to come from this far behind the disc (formula in build-now.md)
        behind = 75 * np.cos(np.radians(exit_angle(546.1, angle))) ** 2 / np.cos(np.radians(angle)) ** 2
        focus = behind + 10                                # the camera is 10 mm in front of the disc
        setup = steep_setup(angle, lens=NO_LENS, slit_distance=50.0, slit_width=slit,
                            camera_distance=10.0, camera_focus=focus)
        widths = []
        for w in (435.8, 546.1, 656.3):
            x, y, share = shoot(w, **setup)
            middle_rows = x[np.abs(y) < 0.03]
            widths.append(line_width_mm(middle_rows) / mm_per_nm(w, **setup))
            if w == 546.1:
                light = light_caught(share, **setup)
        print(f"   {angle:5.1f}   {slit:.1f} mm   {focus:7.0f} mm   " + "".join(f"{v:9.2f}" for v in widths)
              + f"   {100 * light / normal:9.0f} %")


def experiment_8():
    angles = (0, 21.6, 35, 47.6)
    normal = light_caught(shoot(546.1, **PHONE)[2])

    print("\n8a. MY PHONE (Galaxy A05s): does the spectrum fit, and how sharp is it? (546 nm, slit 0.1 mm)")
    print("   angle   400-700 nm covers      one pixel   sharp phone lens    blurry phone lens   light")
    for angle in angles:
        setup = steep_setup(angle, **PHONE)
        first, last = place(400, **setup) / PHONE_PIXEL, place(700, **setup) / PHONE_PIXEL
        fits = "fits" if max(-first, last) < PHONE_PIXELS / 2 else "TOO WIDE"
        scale = mm_per_nm(546.1, **setup)
        x, _, share = shoot(546.1, **setup)
        sharp = line_width_mm(x)
        blurry = line_width_mm(shoot(546.1, **setup, camera_blur=0.005)[0])       # 0.005 mm = 4 pixels
        print(f"   {angle:5.1f}   {last - first:5.0f} of {PHONE_PIXELS} px, {fits}   {PHONE_PIXEL / scale:.3f} nm"
              f"   {sharp / scale:.2f} nm = {sharp / PHONE_PIXEL:.1f} px   {blurry / scale:.2f} nm = {blurry / PHONE_PIXEL:.1f} px"
              f"   {100 * light_caught(share, **setup) / normal:4.0f} %")

    print("\n8b. FAIR TEST: calibrate, then something moves. Biggest error at 436, 589, 656 nm")
    print("    first number: as it is; second number: corrected with the 546.1 nm mercury line")
    moves = {"disc turns 0.06 deg": {"grating_tilt": 0.06}, "phone turns 0.06 deg": {"camera_angle": 0.06},
             "both turn 0.06 deg": {"grating_tilt": 0.06, "camera_angle": 0.06},
             "disc 5 C warmer": {"track_nm": 740 * 70e-6 * 5}}             # plastic grows 70 millionths per degree
    print("   angle" + "".join(f"{name:>23s}" for name in moves))
    known, green, checked = LINES != HIDDEN, LINES == 546.1, np.isin(LINES, (435.8, HIDDEN, 656.3))
    for angle in angles:
        built = {**DESIGN, **steep_setup(angle, **PHONE), "lens_error": 0.7, "track_rotation": 0.6}
        built["grating_tilt"] += 1.3                                       # built a bit wrong, like experiment 4

        def photo(changes):
            moved = {**built, **{key: built[key] + value for key, value in changes.items()}}
            return np.array([place(w, n=40_000, **moved) for w in LINES]) / PHONE_PIXEL

        before = photo({})
        to_nm = calibrate_tilted(before[known], LINES[known], angle)
        row = f"   {angle:5.1f}"
        for changes in moves.values():
            after = photo(changes)
            shift = (after - before)[green]                                # how far the mercury line moved
            errors = [np.abs(to_nm(p) - LINES)[checked].max() for p in (after, after - shift)]
            row += f"{errors[0]:11.2f} -> {errors[1]:.3f} nm"
        print(row)


def draw(spectrum):
    ink, grey = "#0b0b0b", "#52514e"
    fig, ax = plt.subplots(figsize=(10, 4.5), facecolor="#fcfcfb")
    ax.set_facecolor("#fcfcfb")
    ax.plot(spectrum, color="#2a78d6", lw=1.5)
    for w, p in zip(LINES, find_lines(spectrum)):
        shift = {577.0: (16, 32), 579.1: (14, 19), 589.3: (28, 6)}.get(w, (0, 6))    # no overlapping labels
        ax.annotate(f"{w}", (p, spectrum[int(round(p))]), shift, textcoords="offset points",
                    ha="center", fontsize=9, color=ink)
    ax.set_title("Simulated spectrum, achromat (labels: true wavelength in nm)", loc="left", color=ink)
    ax.set_xlabel("Pixel", color=grey)
    ax.set_ylabel("Photons counted", color=grey)
    ax.margins(y=0.05)
    ax.set_ylim(0, None)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig("ray_spectrum.png", dpi=150, bbox_inches="tight")
    print("   picture saved: ray_spectrum.png")


# ---------------------------------------------------------------- 8. START
if __name__ == "__main__":
    experiments = [experiment_0, experiment_1, experiment_2, experiment_3, experiment_4,
                   experiment_5, experiment_6, experiment_7, experiment_8]
    chosen = [int(a) for a in sys.argv[1:]] or range(len(experiments))
    for number in chosen:
        experiments[number]()
