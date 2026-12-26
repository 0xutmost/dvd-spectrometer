# DVD Spectrometer

A low-cost spectrometer that uses a piece of DVD as the diffraction grating and a phone as the camera. The goal is to measure wavelengths **with honest error bars**, not just to see a rainbow.

> **Status: design stage.** The physics model, test plan and parts list are here. The instrument is not built yet, and there are no measurements or analysis code yet. I am publishing the project from the start, so the predictions are public before the results.

![Hand-drawn notes: spectrometer light path, DVD track spacing and the grating equations](media/selected/design-notes-1.jpg)

## Why

I want to measure the wavelengths in a light source (lamps, LEDs, daylight, flames), but a real spectrometer costs hundreds of dollars. A DVD's data tracks repeat every 0.74 µm, close to the wavelength of visible light, so they work as a diffraction grating with about 1,350 lines per millimetre.

## How it works

```
light source (CFL / LED / daylight on white paper)
   │
   ▼
slit: two razor blades, 0.1–0.3 mm gap
   │  about 20–30 cm, no lens in v1
   ▼
transmission grating: clear layer peeled from a DVD
   │  first order, about 33° (violet) to 71° (red)
   ▼
phone camera: locked exposure, ISO, focus and white balance
   │
   ▼
Python: photo → 1D spectrum → peak fits → pixel-to-wavelength calibration → spectrum ± errors
```

Each wavelength leaves the grating at its own angle, given by d sin θ = mλ. Lamps with known mercury lines turn pixel positions into nanometres. A known line that is **not** used in the calibration then shows how accurate the instrument really is.

Full model: [docs/how-it-works.md](docs/how-it-works.md)

## Approach

1. **Predict.** Work out line angles, resolution limits and temperature drift by hand.
2. **Simulate.** Model the slit, grating, camera and noise, then compare designs.
3. **Build.** 3D-printed body with adjustable slit, grating and phone mounts.
4. **Compare.** Put measured values next to the predictions, with uncertainties.

## Versions

| Version | What changes |
|---|---|
| v1 | Slit, DVD grating and phone camera, no lens |
| v2 | Adds an achromatic collimator lens (f = 100–150 mm) |
| v3 (idea) | Dedicated detector, such as a Raspberry Pi camera or a linear CCD |

## Progress

- [x] Physics model and prediction table
- [x] Test plan, simulation plan and draft parts list
- [ ] Fill in the predictions and pass/fail thresholds
- [ ] 30-minute prototype and camera noise measurements
- [ ] Simulation and analysis code
- [ ] CAD and 3D-printed body
- [ ] Calibration and tests
- [ ] Results: measured against predicted

## What's in this repository

| Path | Contents |
|---|---|
| [docs/how-it-works.md](docs/how-it-works.md) | Physics model, formulas and prediction table |
| [docs/plan.md](docs/plan.md) | Success tests, risks and timeline |
| [docs/simulation-plan.md](docs/simulation-plan.md) | What to simulate and how to check it |
| [docs/source-guide.md](docs/source-guide.md) | Background guide: optics, lenses, build steps, calibration |
| [docs/decisions.md](docs/decisions.md) | Design decisions and reasons |
| [cad/notes.md](cad/notes.md) | Mechanical design notes and review checklist |
| [bom/bom.csv](bom/bom.csv) | Parts list with estimated prices |
| [LOG.md](LOG.md) | Work log |

<details>
<summary>More handwritten notes: disc comparison and slit design</summary>

![Hand-drawn notes: CD, DVD and Blu-ray comparison table, razor-blade slit holder sketch and analysis outline](media/selected/design-notes-2.jpg)

</details>

## Safety

- Never look at the Sun, or point the spectrometer at it. Use daylight reflected from white paper.
- Use lasers under 5 mW only, and watch for reflections off the disc.
- Razor blades and split discs are sharp. Cut away from your hands.
- CFL bulbs contain a little mercury. If one breaks, air the room and do not vacuum.

## Contributing

Corrections to the physics, questions and build ideas are welcome. Please open an issue.

## License

[MIT](LICENSE) © 2026 Imomaliyev Maksudali. You can use, change and share everything here, as long as you keep the copyright notice.
