# 3-in-1 DVD spectrometer

A low-cost spectrometer that uses a piece of DVD as the diffraction grating and a phone as the camera. The goal is to measure wavelengths **with honest error bars**, not just to see a rainbow.

> **Status (2026-12-30): designed and simulated, not built.** Every number below comes from a simulation. The predictions are public before the results, so anyone can check later how right they were.

![Three setups of the same spectrometer, and the light path from above](media/selected/design-3-setups.png)

One body holds the lamp side, the slit, the lens and the DVD. Three detector holders fit on the same two cones:

| | Setup 1 | Setup 2 | Setup 3 (later) |
|---|---|---|---|
| Detector | Phone | The same phone | USB camera, 25 mm lens |
| Uses | First rainbow | Second rainbow | Second rainbow |
| Range | 400-700 nm | 400-660 nm | About 45 nm at once |
| Line width, simulated | 0.52 nm | 0.22 nm | 0.13 nm |
| Line width, expected for a real build | 0.6-0.8 nm | 0.25-0.35 nm | 0.1-0.15 nm |
| Parts | About $43-66 for both | | About $56-62 more |

All numbers, tolerances and limits: **[docs/spec-sheet.md](docs/spec-sheet.md)**

![Simulated spectrum of mercury, neon and sodium lines in setups 1 and 2](media/selected/simulated-spectrum.png)

## Why

I want to measure the wavelengths in a light source (lamps, LEDs, daylight, flames), but a real spectrometer costs hundreds of dollars. A DVD's data tracks repeat every 0.74 µm, close to the wavelength of visible light, so they work as a diffraction grating with about 1,350 lines per millimetre.

## How it works

```
lamp
  ▼
slit: two razor blades, 0.1 mm apart
  ▼  146 mm
lens: achromat, f = 150 mm, makes the light parallel
  ▼  45 mm
DVD: clear layer of a DVD-R, turned by 60°
  ▼  the first rainbow leaves around 53°, the second one around 98°
small hole (1.5 mm) and phone, focus on "far"
  ▼
app: photo → curve → lines → pixels to nanometres → spectrum ± errors
```

Each wavelength leaves the DVD at its own angle: d (sin θᵢ + sin θₘ) = mλ. Known mercury and neon lines turn pixels into nanometres. A known line that is **not** used in the calibration then shows how accurate the instrument really is.

## Try it without building anything

- **App:** download [spectrum.html](code/spectrum_app/spectrum.html), open it in a browser and press "Load example". It works offline.
- **Simulation:** with [uv](https://docs.astral.sh/uv/) installed:

```bash
uv run python code/spectrometer_sim/three_in_one.py
```

- **Tests:**

```bash
uv run pytest code
uv run python code/spectrum_app/make_test_photos.py
node --test code/spectrum_app/test_core.mjs
```

## What's in this repository

| Path | Contents |
|---|---|
| [docs/spec-sheet.md](docs/spec-sheet.md) | **Start here:** characteristics, tolerances, limits |
| [bom/README.md](bom/README.md) | Shopping list in four steps, with links and prices |
| [docs/build-guide.md](docs/build-guide.md) | How to build it (not tried yet) |
| [docs/decisions.md](docs/decisions.md) | Every design decision, why, and what is still open |
| [cad/](cad/notes.md) | STEP model and print plates |
| [code/spectrometer_sim/](code/spectrometer_sim/) | Ray simulation: `three_in_one.py` (final design), `ray_sim.py` (v3), [results](code/spectrometer_sim/results.txt) |
| [code/spectrum_app/](code/spectrum_app/README.md) | App: photo to spectrum |
| [code/sim/forward_model.py](code/sim/forward_model.py) | First simple model of the spectrum on the sensor |
| [docs/how-it-works.md](docs/how-it-works.md) | Physics model, formulas and prediction table |
| [docs/plan.md](docs/plan.md), [docs/simulation-plan.md](docs/simulation-plan.md) | Success tests, risks, what to simulate |
| [docs/source-guide.md](docs/source-guide.md) | Background guide: optics, lenses, calibration |
| [docs/build-now.md](docs/build-now.md) | A cardboard version from home parts |
| [LOG.md](LOG.md) | Work log |

Older designs, kept for the history: [v3 plan](docs/v3-prep.md), [v3](docs/v3-design.md), [v4](docs/v4-design.md).

## Progress

- [x] Physics model
- [x] Design and CAD of all three setups
- [x] Simulation of the design, of building mistakes and of the calibration
- [x] App for setups 1 and 2, tested on simulated photos
- [x] Parts list
- [ ] Cardboard test: is the second rainbow bright enough?
- [ ] My own predictions Q1-Q10, before building
- [ ] Measure phone and lens, print, assemble
- [ ] Calibration, tests, measured against predicted

<details>
<summary>First handwritten notes</summary>

![Hand-drawn notes: light path, DVD track spacing and the grating equations](media/selected/design-notes-1.jpg)

![Hand-drawn notes: CD, DVD and Blu-ray comparison table, razor-blade slit holder sketch and analysis outline](media/selected/design-notes-2.jpg)

</details>

## Safety

- Never look at the Sun, or point the spectrometer at it. Use daylight reflected from white paper. No lasers and no germicidal UV lamps either.
- Keep lamps at least 20 cm from the slit. A hot bulb softens the plastic and can loosen the blades.
- Razor blades and split discs are sharp. Wear gloves and safety glasses.
- Fluorescent lamps contain a little mercury. If one breaks, air the room and do not vacuum.
- Never open a lamp or a power strip.
- The design has only been checked on a computer. Someone qualified should check it before use.

## Contributing

Corrections to the physics, questions and build ideas are welcome. Please open an issue.

## License

[MIT](LICENSE) © 2026 Imomaliyev Maksudali. You can use, change and share everything here, as long as you keep the copyright notice.
