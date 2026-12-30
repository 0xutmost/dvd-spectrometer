# v3 directly: preparation (2026-12-27)

> **Old plan, kept for the history.** What I am building now: [spec-sheet.md](spec-sheet.md).

Decision: no finished v1 or v2. Design v3 from the start and test it **one module at a time**. A 30-minute look with a phone is a test of the grating and slit, not a version.

v3 = slit + collimator lens + grating + camera lens + dedicated detector + rigid printed body.

## Detector options (I choose; write it in decisions.md)
| Option | Cost | For | Against |
|---|---|---|---|
| **A. USB camera with manual exposure (mentor's pick)** | ~$15-40 (estimate, not checked) | Works with Linux + Python, no soldering, fast to first data | Small sensor; colour versions have a colour filter grid, so mono is better |
| B. TCD1304 linear CCD + STM32 | Chip alone ~$38 at LCSC, ~$66 at DigiKey (search, 2026-12-27), plus board and ADC | 3648 pixels in a line, my own timing electronics (close to the ASIC work) | Expensive, needs good soldering; open drivers found are for STM32/Teensy, none for ESP32 |
| C. Phone | 0 | Already here | Hard to mount repeatably, hidden processing |

Make the detector holder a separate printed part, so A can become B later (v4).

## Preparation gates (do not skip one)
| Gate | Work | Pass when |
|---|---|---|
| G1 Requirements | Headline metric, wavelength range, budget | One number each, with a unit |
| G2 Layout | Choose grating (DVD ~1350 lines/mm, or film 600 or 1000 lines/mm), both focal lengths, slit width | 400-700 nm fits on the detector, by hand calculation |
| G3 Prediction | Q1-Q10 redone for v3; resolution split into slit, grating, pixels | Every row has a number |
| G4 Simulation | S1 + S2 with v3 numbers | Returns the true wavelengths on a fake spectrum |
| G5 CAD | Slit, lens, grating, detector holders; one focus and one angle adjustment | Parts fit in the assembly; light path is clear |
| G6 Check | After 24 h, recheck every number | Written in decisions.md, then order the same day |

## After the parts arrive
1. Detector alone: dark frames, noise, does the signal double when exposure doubles?
2. Grating + slit by eye or phone: separate lines from a fluorescent lamp.
3. Collimator alone: beam stays the same width over 1 m.
4. All together: focus, calibrate, then success tests 1-7.

If something fails, only one module is new, so I know where to look.

## Parts to order at G6 (all prices are estimates)
| Part | Cost |
|---|---|
| USB camera, manual exposure, mono if affordable | $15-40 |
| 2 lenses, collimator achromat first (camera lens may come with the camera) | $10-40 |
| DVD-R x2, or grating film | $1-5 |
| Blades, black tape, M3 screws, print | $5-15 |
| **Total** | **~$31-100** |
