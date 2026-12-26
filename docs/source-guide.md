# DVD spectrometer: complete guide

Dec 17, 2026 · @Mak

A spectrometer splits light into its wavelengths and measures how bright each one is. A DVD does the splitting for almost nothing, because its data tracks form a diffraction grating with 1,351 lines per millimetre; with good lenses and careful calibration, a $5–60 build can approach sub-nanometre resolution and become a research instrument.

## How it works

Light enters through a narrow slit, a collimator lens makes it parallel, the DVD grating sends each wavelength off at a different angle, and a camera records where each colour lands; calibrating pixel position against known lines turns the photo into a spectrum.

*Diagram: A DVD sends each colour to its own angle (DVD spectrometer light path · source to analysis)*

The slit and collimator set how sharp each line is, the grating sets how far colours spread, and calibration sets how accurate the wavelengths are. The first build can skip the collimator; light going straight through (zero order) stays white and is not used.

## The physics: why a DVD splits light

A DVD’s spiral track repeats every 0.74 µm, close to the wavelength of visible light (0.4–0.7 µm). Light scattered from neighbouring tracks interferes, and each wavelength adds up in phase at its own angle, so white light fans out into a rainbow.

**1. Interference from many lines.** By Huygens’ principle, every track acts as a new source of waves. Two neighbouring tracks a distance d apart send light to angle θ with a path difference d sin θ. The waves add up when this equals a whole number of wavelengths:

```latex
d \sin\theta_m = m\lambda \qquad (m = 0, \pm1, \pm2, \dots)
```

This is the grating equation at normal incidence. If light arrives at angle θᵢ, it becomes d(sin θᵢ + sin θₘ) = mλ, with signs set by which side of the normal each angle lies.

**2. Why the peaks are sharp.** With N illuminated lines, the intensity is the N-slit pattern:

```latex
I(\theta) = I_0 \left(\frac{\sin(N\varphi/2)}{\sin(\varphi/2)}\right)^2, \qquad \varphi = \frac{2\pi d \sin\theta}{\lambda}
```

The main peaks get N² times brighter and about N times narrower as N grows. A 1 mm patch of DVD already holds about 1,350 lines.

**3. Dispersion: how far apart colours land.**

```latex
\frac{d\theta}{d\lambda} = \frac{m}{d \cos\theta}
```

Smaller d (DVD, Blu-ray) and higher order m spread the colours further apart. For a DVD at 589 nm this is about 2.2 × 10⁻³ rad/nm (0.13° per nm).

**4. Resolving power: the finest detail.** Two wavelengths Δλ apart can just be separated (Rayleigh criterion) when

```latex
R = \frac{\lambda}{\Delta\lambda} = mN
```

The sodium D doublet (589.0 and 589.6 nm) needs R ≈ 1,000. A 1 mm beam on a DVD in first order gives R ≈ 1,350, so in theory a DVD can split it; slit width, pixels and lens blur usually limit you first.

**5. First-order angles at normal incidence**

| Disc | Track pitch d | Lines per mm | 400 nm | 550 nm | 700 nm | Usable orders |
| --- | --- | --- | --- | --- | --- | --- |
| CD | 1.6 µm | 625 | 14.5° | 20.1° | 25.9° | m = 1, 2, 3 (orders 2 and 3 overlap) |
| DVD | 0.74 µm | 1,351 | 32.7° | 48.0° | 71.1° | m = 1 only |
| Blu-ray | 0.32 µm | 3,125 | none | none | none | Only in reflection near grazing or Littrow, and only for λ < 2d = 640 nm |

A CD is easier to align; a DVD gives about twice the dispersion and a clean single order, but the camera sits at a steep angle (about 30–70°).

**6. Where the colours come from.** Hot solids (the Sun, incandescent bulbs) give a continuous blackbody spectrum (Planck’s law; peak by Wien’s law). Gases give sharp emission lines at energies E = hc/λ set by electron energy levels: mercury in fluorescent lamps at 404.7, 435.8 and 546.1 nm; sodium at 589.0 and 589.6 nm; hydrogen H-α at 656.3 nm. Cooler gas in front of a hot source removes the same lines, giving the dark Fraunhofer lines in sunlight.

## Design choices

Start with a peeled-DVD transmission grating, a razor-blade slit and a phone camera with locked settings; add lenses once the basic version works.

| Choice | Option | Pros | Cons | Pick |
| --- | --- | --- | --- | --- |
| Grating mode | Transmission (peeled, clear DVD layer) | Simple straight-through geometry | Need to separate the disc layers | **Start here** |
|  | Reflection, Littrow setup (light returns along its own path) | Largest possible dispersion; works for Blu-ray | Harder alignment | Advanced upgrade |
| Slit | Two razor blades, gap 0.1–0.3 mm | Adjustable; straight edges | Sharp | **Yes** |
|  | Cut aluminium foil or black tape | Easy | Ragged edges blur lines | First prototype only |
| Collimation | Slit far from grating (20–30 cm) | No lens needed | Dimmer, softer lines | **Start here** |
|  | Lens with slit at its focal point | Brighter, sharper | Alignment work | Upgrade (see Lenses) |
| Detector | Phone camera in manual / Pro mode | Already have it; good lens | Auto white balance and gamma distort intensities | **Yes, with locked settings** |
|  | Raspberry Pi HQ camera or USB webcam | Fixed mount, scriptable, RAW data | Costs money | Upgrade |

**Slit width rule:** a narrower slit gives sharper lines but less light. Start around 0.2 mm, then narrow it until lines stop getting sharper.

**Camera rules:** lock exposure, ISO, focus and white balance; never let a peak saturate; shoot RAW if possible; average several frames.

**Geometry:** for a DVD in transmission, tilt the camera about 45–50° from the slit–grating line so green lands mid-frame. Cut the grating from near the **outer edge** of the disc, where the spiral track is least curved.

## Lenses and optics

The single best upgrade is an **achromatic collimator lens** (f ≈ 100–150 mm) with the slit at its focal point; the collimator’s focal length and the slit width, not the camera lens, set your resolution.

**Why achromatic.** Glass bends blue more than red (dispersion), so a single lens focuses each colour at a different distance. For ordinary BK7 glass, the focal length changes by about 1.6% across the visible range: roughly 1.6 mm for a 100 mm lens, enough to blur half your spectrum. An achromatic doublet glues two glasses (crown and flint) whose errors cancel, so the whole spectrum focuses together. Concave mirrors have no chromatic aberration at all, which is why research spectrometers (Czerny–Turner) use them.

**Two lenses, two jobs**

1. **Collimator (focal length f₁):** slit at its focal point, so parallel light hits the grating at one angle.
2. **Camera lens (focal length f₂):** focuses each parallel beam to a line on the sensor. The phone’s own lens already does this job well.

**The key formulas** (ignoring small geometric factors):

```latex
\Delta\lambda_{\text{slit}} \approx \frac{w}{f_1 \, (d\theta/d\lambda)} \qquad \text{linear dispersion on sensor} = f_2 \, \frac{d\theta}{d\lambda}
```

The slit-limited resolution depends on slit width w and collimator focal length f₁ only. Example for a DVD at 589 nm (dθ/dλ ≈ 2.2 × 10⁻³ rad/nm): w = 0.1 mm and f₁ = 100 mm give Δλ ≈ 0.45 nm, enough to split the sodium doublet (0.6 nm). The camera lens f₂ only has to spread that over at least 2 pixels.

**Camera focal length is a trade-off: range vs detail** (Raspberry Pi HQ camera, 1.55 µm pixels, about 6.3 mm sensor width; my estimates)

| Camera lens f₂ | Horizontal field of view | Pixels per nm (DVD, 589 nm) | Visible range in one shot |
| --- | --- | --- | --- |
| 6 mm | about 55° | about 9 | Whole visible spectrum |
| 16 mm | about 22° | about 23 | About 445–635 nm |
| 50 mm | about 7° | about 70 | A window of about 60 nm |

The DVD spreads violet to red over about 38°, so a long lens sees only part of the spectrum: either rotate the camera and stitch shots, or use a CD for a quick full-range overview.

**Lens options**

| Lens | Where to get it | Best use | Quality | Approx. cost |
| --- | --- | --- | --- | --- |
| Achromatic doublet, f = 100–150 mm, 25 mm diameter | Optics suppliers or online marketplaces | Collimator | High | $10–40 |
| Objective lens from old or broken binoculars | Second-hand markets | Collimator | High (already an achromat) | $0–10 |
| Old 35 mm camera lens, 50 mm f/1.8 | Second-hand markets | Collimator or camera lens | Very high (multi-element, corrected) | $15–40 |
| Raspberry Pi HQ camera + C/CS-mount 16 or 25 mm lens | Electronics shops | Detector + camera lens | High; RAW and scriptable | $50–80 |
| M12 board lenses (6–25 mm) | For webcams and Pi cameras | Camera lens | Medium | $3–10 |
| Front-surface concave mirror | Telescope parts | Replaces lenses; no chromatic aberration | High | Varies |
| Magnifying glass (single lens) | Home | First test only | Low | $0 |

Prices are my estimates; check local availability.

**Specs that matter, in order:** achromatic correction; focal length; f-number matched between collimator and camera lens (so no light is lost); anti-reflection coating; a rigid mount.

**Upgrade path**

1. Phone only, no lenses (first light, calibration practice).
2. Add an achromatic collimator (f₁ = 100 mm) with the slit at its focus; keep the phone as camera.
3. Switch to a Raspberry Pi HQ camera with a 16 or 25 mm lens for RAW, scriptable data.
4. Littrow reflection setup with a DVD or Blu-ray for maximum dispersion.

## Materials

The basic build costs about $5–20 and the lens upgrade adds about $10–80 (my estimates; Tashkent prices vary).

| Item | Purpose | Approx. cost | Needed? |
| --- | --- | --- | --- |
| DVD-R or old DVD (2–3, to allow mistakes) | The grating | $0–1 | Yes |
| Old CD and Blu-ray disc | Comparison gratings | $0–1 | Optional |
| Black cardboard (cereal box) or 3D-printed housing | Light-tight body | $0–2 | Yes |
| Matte black paint, tape or paper | Kills stray reflections inside | $1–2 | Yes |
| 2 razor blades | Adjustable slit | $1 | Yes |
| Craft knife, scissors, ruler, protractor | Cutting, measuring angles | $0–3 | Yes |
| Strong tape (packing tape) | Peeling DVD layers; assembly | $1 | Yes |
| Phone holder / small tripod | Keeps camera fixed | $3–10 | Yes |
| Phone with manual camera mode or RAW app | Detector | Have it | Yes |
| Compact fluorescent lamp (CFL) | Calibration (mercury lines) | $1–3 | Yes |
| Neon indicator bulb | Extra calibration lines in the red | $1 | Recommended |
| Achromatic lens, f = 100–150 mm (or binocular objective) | Collimator | $0–40 | Upgrade |
| Raspberry Pi HQ camera + 16 or 25 mm lens | Scriptable RAW detector | $50–80 | Upgrade |
| Thermometer (or a DS18B20 sensor on an ESP32) | Logs temperature drift | $2–5 | Precision upgrade |
| Red (\~650 nm) and green (\~532 nm) laser pointers, under 5 mW | Track-pitch measurement; extra calibration | $3–8 | Optional |
| Assorted LEDs, resistors, power supply | LED spectra; Planck-constant experiment | $2–5 | Optional |
| Table salt + gas flame (with an adult) | Sodium 589 nm lines | $0 | Optional |

**Software (free):** Python with NumPy, SciPy, matplotlib and Pillow or OpenCV; ImageJ / Fiji for quick looks; LaTeX on Overleaf for the write-up. Line wavelengths: [NIST Atomic Spectra Database](https://physics.nist.gov/PhysRefData/ASD/lines_form.html).

## Build steps

An evening for the first prototype, a weekend to make it rigid, then the lens upgrade.

1. **Make the grating.** Cut a 2 × 2 cm piece from near the outer edge of a DVD-R. A DVD is two 0.6 mm polycarbonate halves glued together: work a knife into the edge and split them. On the half with the dye or silver layer, press packing tape on and pull it off until the piece is clear. Hold it up to a lamp: you should see bright rainbows. Discs differ, so keep spares.
2. **Make the slit.** Tape two razor blades edge to edge on black card with a 0.1–0.3 mm gap (use a sheet of paper as a spacer, then remove it). Keep the edges exactly parallel.
3. **Build the body.** A long black box (20–30 cm): slit at one end, grating at the other, inside lined with matte black. Cut the grating end at about 45–50° so the camera can look along the first order.
4. **Mount the camera.** Phone lens right against the grating, fixed in a holder so nothing moves between shots. Cover gaps with black tape.
5. **First light.** Point the slit at a white surface lit by daylight (never at the Sun). Adjust the angle until violet to red fits in the frame.
6. **Check with a CFL.** You should see sharp separate lines (blue 435.8 nm, green 546.1 nm, a group in the orange-red). Fuzzy lines: narrow the slit or refocus.
7. **Add the collimator (upgrade).** Put the achromatic lens one focal length from the slit, so light leaving it is parallel. To check, set a camera’s focus to infinity (or focus it on something far away first) and look back through the lens at the lit slit: when the slit looks sharp, it sits at the focal point. Then place the grating right after the lens.
8. **Lock everything.** From now on camera, grating, lens and slit must not move, or the calibration is lost. Mark positions with tape.
9. **Document as you go.** Photos of every version, settings and failures in your lab notebook on GitHub.

## Calibration and analysis

The camera gives pixels, not nanometres: fit known lines to turn pixel position into wavelength, then report every wavelength with an uncertainty.

1. **Extract a spectrum.** Load the photo, take the rows across the spectrum band, average them into one intensity-vs-pixel curve. Subtract a dark frame (same settings, slit covered).
2. **Find peaks.** scipy.signal.find\_peaks on the CFL spectrum; refine each centre with a Gaussian fit (scipy.optimize.curve\_fit) for sub-pixel precision.
3. **Calibrate.** Match peaks to known lines (mercury 404.7, 435.8, 546.1 nm; neon lines in the red) and fit wavelength vs pixel. Start with a quadratic; the better method is in Precision upgrades.
4. **Check residuals.** Plot fit minus true wavelength for each line; expect roughly 1–3 nm at first.
5. **Validate on a line you did not use** (sodium 589 nm or a laser). That is your honest accuracy.
6. **Uncertainty budget.** Combine peak-centre scatter over repeated frames, calibration fit uncertainty, and drift between shots.

Starter code:

```python
import numpy as np
from PIL import Image
from scipy.signal import find_peaks
from scipy.optimize import curve_fit

img = np.asarray(Image.open("cfl.jpg").convert("L"), dtype=float)
dark = np.asarray(Image.open("dark.jpg").convert("L"), dtype=float)
band = (img - dark)[rows_top:rows_bottom, :]   # rows covering the spectrum
spectrum = band.mean(axis=0)

peaks, _ = find_peaks(spectrum, prominence=10)

def gauss(x, a, x0, s, c):
    return a * np.exp(-(x - x0)**2 / (2 * s**2)) + c

centres = []
for p in peaks:
    x = np.arange(p - 6, p + 7)
    popt, pcov = curve_fit(gauss, x, spectrum[x], p0=[spectrum[p], p, 2, 0])
    centres.append((popt[1], np.sqrt(pcov[1, 1])))

# match chosen centres to known lines, then:
# coeffs = np.polyfit(pixel_centres, known_nm, 2)
```

**Intensity caution:** phone cameras apply colour filters (Bayer pattern), gamma and white balance, so peak heights are not true brightness. Wavelengths are reliable once calibrated; relative intensities need a separate correction (for example with an incandescent lamp as an approximate blackbody).

## Precision upgrades

Resolution (how close two lines can be and still separate) and precision (how exactly you locate one line) are limited by different physics; improve them separately, and benchmark with the sodium doublet (589.0 / 589.6 nm).

**Resolution upgrades, easy to advanced**

| Upgrade | Physics behind it | Gain |
| --- | --- | --- |
| Grating cut from the outer edge of the disc | The spiral track is curved; curvature (astigmatism) is smallest at large radius | Sharper lines for free |
| Collimate: slit at the focal point of an achromat | Parallel rays hit the grating at one angle, so each wavelength leaves at one angle | Sharper and brighter |
| Narrower slit, longer collimator focal length | Δλ ≈ w / (f₁ · dθ/dλ) | Directly sets the slit limit |
| Illuminate more lines (wider collimated beam) | R = mN; a 5 mm beam covers about 6,750 lines | Theoretical limit about 0.1 nm |
| Focusing lens onto the sensor | The basic layout of research spectrometers (Czerny–Turner style) | Turns the build into a real instrument |
| Littrow reflection, 2d sin θ = mλ | Largest dispersion a grating can give; Blu-ray works this way for λ < 640 nm | More nm per pixel |
| Match slit image to pixels | Nyquist sampling: about 2 pixels per resolution element | No wasted resolution |

**Precision upgrades**

- **Gaussian fits:** with good signal, line centres to about 0.1 pixel, far finer than one pixel.
- **Average many frames:** noise falls as 1/√(number of frames).
- **Linear data:** RAW files, one colour channel, dark frame subtracted, no saturated peaks.
- **Temperature:** polycarbonate expands about 7 × 10⁻⁵ per kelvin, so a 10 °C change shifts lines by about 0.4 nm at 589 nm. Put a calibration lamp in every photo, or log temperature and correct.
- **Physics-model calibration:** instead of a polynomial, fit the grating equation plus camera geometry (d, angles, focal length) to many known lines (mercury, neon, lasers). Fewer free parameters give better accuracy between lines, and the fit measures the DVD’s track pitch precisely.
- **Advanced:** measure the instrument’s line shape with a laser and sharpen spectra by deconvolution (Richardson–Lucy).

## Experiments to run

Start with simple checks, then move to questions a write-up can answer; the research-level ones fit the IYPT 2027 Problem 2 deep study (check the official wording on [iypt.org](https://iypt.org/iypt-2027-problems/)).

| # | Experiment | What you learn | Level |
| --- | --- | --- | --- |
| 1 | Measure the DVD track pitch with a laser: d = λ / sin θ | Grating equation; compare with 0.74 µm | Start |
| 2 | Spectra of a CFL, white LED, incandescent bulb and daylight | Line vs continuous spectra; LED phosphors | Start |
| 3 | Fraunhofer lines in daylight (Na 589 nm, H-α 656.3 nm, H-β 486.1 nm, Mg near 517 nm) | Absorption in the Sun’s atmosphere | Medium |
| 4 | Sodium flame (salt in a gas flame) | Emission lines; can you see the doublet? | Medium |
| 5 | Coloured solutions at different concentrations | Beer–Lambert law: absorbance ∝ concentration | Medium |
| 6 | LED colours vs their turn-on voltage | Planck’s constant from eV ≈ hc/λ | Medium |
| 7 | Hydrogen spectrum tube (ask your school lab) | Rydberg constant from the Balmer lines | Medium |
| 8 | Resolution vs slit width, beam size, collimation | Test R = mN and Δλ ≈ w/(f₁·dθ/dλ) against reality | Research |
| 9 | CD vs DVD vs Blu-ray (including Littrow) | How track pitch sets dispersion, orders and range | Research |
| 10 | Line drift vs temperature | Thermal expansion of polycarbonate, measured optically | Research |
| 11 | Can a $5 DVD split the sodium D doublet (0.6 nm)? | Find what really limits a low-cost build | Research |

## Research uses and paper plan

The main use is a paper on the resolution limits of a low-cost DVD spectrometer; the same instrument then measures constants, analyses materials, and links to CosmicWatch.

**Paper:** *What limits the resolution of a DVD-grating spectrometer, and how close can a low-cost build get to R = mN?*

- **Variables:** slit width, illuminated beam size, collimator focal length, disc type, temperature.
- **Model:** each limit (grating, slit, pixels, lens aberration, track curvature) predicted separately, then combined.
- **Data:** measured line widths vs each variable, with error bars; sodium doublet as the benchmark.
- **Outlet:** Journal of Emerging Investigators (submit by about mid-August 2027); also the IYPT 2027 Problem 2 deep study in your open notebook.

**Other uses**

| Use | What you’d do | Value |
| --- | --- | --- |
| Fundamental constants | Rydberg constant from hydrogen Balmer lines; Planck’s constant from LEDs | Classic, clean physics with error analysis |
| Applied spectroscopy | Beer–Lambert absorption (chlorophyll, dyes, water samples); flame tests for Na, K, Li, Sr, Cu | Shows the instrument is useful |
| Atmosphere and Sun | Fraunhofer lines; sky colour vs Sun height (Rayleigh scattering) | Links to astronomy |
| CosmicWatch link | Measure the scintillator’s blue glow under a UV LED and compare with the silicon photomultiplier’s sensitivity curve | Ties your two projects together |
| Open source and teaching | Design, code and an Uzbek guide on GitHub so any school can build one for about $5 | Impact beyond yourself |
| MIT Maker Portfolio | Built, characterised and improved instrument with error bars | Physics inside engineering |

## What to study

Topics 1–5 are enough to build it, 6–9 to understand what it measures, 10–11 to write it up properly.

| # | Topic | Key ideas | Where to read |
| --- | --- | --- | --- |
| 1 | Waves and superposition | Phase, path difference, phasors | Feynman Vol. 1 ch. 29 (Interference); MIT OCW 8.03 |
| 2 | Huygens and diffraction | Single slit, N slits, gratings, intensity pattern | Feynman Vol. 1 ch. 30 (Diffraction); Hecht, *Optics*, diffraction chapter |
| 3 | Resolving power and dispersion | R = mN, Rayleigh criterion, dθ/dλ, overlapping orders | Hecht, *Optics*; Pedrotti, *Introduction to Optics* |
| 4 | Geometric optics | Least time, thin lenses, focal length, imaging a slit, collimation | Feynman Vol. 1 ch. 26–27 |
| 5 | Aberrations | Chromatic aberration, achromatic doublets, astigmatism, f-number | Hecht, *Optics*, aberrations chapter |
| 6 | Atomic spectra | Energy levels, E = hc/λ, emission and absorption lines, Balmer series | Feynman Vol. 3 (opening chapters); Griffiths, *Introduction to Quantum Mechanics* (hydrogen) |
| 7 | Blackbody radiation | Planck’s law, Wien’s law, colour temperature | Feynman Vol. 1 ch. 41; Schroeder, *Thermal Physics* |
| 8 | Absorption | Beer–Lambert law | Any physical chemistry text; IB Chemistry notes |
| 9 | Camera sensors | Pixels, Bayer filter, gamma, linearity, noise, saturation | Raspberry Pi camera documentation; image-sensor articles |
| 10 | Error analysis | Uncertainty propagation, weighted fits, residuals, χ² | Taylor, *An Introduction to Error Analysis* |
| 11 | Data analysis in Python | Peak finding, curve fitting, model-based calibration | Newman, *Computational Physics*; SciPy documentation |

**Reference data:** [NIST Atomic Spectra Database](https://physics.nist.gov/PhysRefData/ASD/lines_form.html). **Free text:** [The Feynman Lectures on Physics](https://www.feynmanlectures.caltech.edu/). **Community builds:** Public Lab’s DIY spectrometry pages (publiclab.org) for ideas; check their physics yourself.

## Safety

- **Never look at the Sun** directly or through the spectrometer or a lens, and never point a camera at it through optics; a collimator lens can focus sunlight enough to burn. Use daylight reflected from white paper or the sky.
- **Lasers:** under 5 mW only, never into anyone’s eyes, watch for reflections off the shiny disc.
- **Blades and knives:** cut away from your hands when splitting DVDs and making slits.
- **Flames:** sodium-flame tests only with an adult present, away from anything flammable.
- **Broken CFLs** contain a little mercury: if one breaks, air the room and don’t vacuum it.
