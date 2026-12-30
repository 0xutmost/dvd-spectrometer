# Specification sheet: 3-in-1 DVD spectrometer (2026-12-30)

**Nothing is built or measured yet.** "Simulated" numbers come from [three_in_one.py](../code/spectrometer_sim/three_in_one.py) (all of them: [results.txt](../code/spectrometer_sim/results.txt); the last digit changes a little from run to run), "expected" ones are my estimate for a careful real build. Measured values get their own column later. All sizes in mm.

One body, one slit, one lens, one piece of DVD. Three detector holders fit on the same two cones, so changing the setup takes two knobs.

![The three setups, and the light path seen from above](../media/selected/design-3-setups.png)

## 1. The three setups
| | Setup 1: whole spectrum | Setup 2: thin lines | Setup 3: thinnest lines |
|---|---|---|---|
| Detector | Phone (Galaxy A05s) | The same phone | USB camera (OV9281) + 25 mm lens |
| Rainbow used | First | Second | Second (or first) |
| Direction of the detector | 52.9° | 99.5° | Swings from 46° to 122° |
| Range | 400-700 nm | 400-660 nm | About 45 nm in one photo |
| Line width at 546 nm, simulated | 0.52 nm | 0.22 nm | 0.13 nm (0.08 with a 0.03 slit) |
| **Line width, expected** | **0.6-0.8 nm** | **0.25-0.35 nm** | **0.1-0.15 nm** |
| **Wavelength error, expected** | **0.1-0.2 nm** | **0.05-0.1 nm** | not known yet |
| One pixel at 546 nm | 0.24 nm | 0.10 nm | 0.035 nm |
| Good for | LEDs, lamps, dyes, first tests | Sodium pair, neon, exact wavelengths | Shape of one line |
| Extra cost | - | - | About $56-62 + shipping |

Line width = how far apart two lines must be to be seen as two. Wavelength error = how wrong the number is. They are different things.

## 2. Line width in each colour (simulated, slit 0.1)
| Colour (nm) | 404.7 | 435.8 | 546.1 | 589.3 | 640.2 | 656.3 | 700 |
|---|---|---|---|---|---|---|---|
| Setup 1 (nm) | 0.46 | 0.48 | 0.52 | 0.51 | - | 0.54 | 0.52 |
| Setup 2 (nm) | 0.19 | 0.21 | 0.22 | 0.20 | 0.15 | 0.13 | no light |
| Setup 2, light compared with 546 nm | 39 % | 55 % | 100 % | 109 % | 85 % | 65 % | 0 |
| Setup 3 (nm) | - | 0.14 | 0.13 | 0.12 | 0.12 | - | - |

![Simulated spectrum in setups 1 and 2](../media/selected/simulated-spectrum.png)

## 3. Fixed numbers
| What | Value | OK range | Note |
|---|---|---|---|
| Slit | 0.1 × 5 | 0.05-0.15 wide | Two razor blades. The same gap at the top and bottom |
| Slit to lens | 146 | 140-150, slides to focus | Flatter side of the lens to the slit |
| Lens | Achromat, 25.4 wide, f = 150 | f = 149-150 | Option F149.2 in the shop |
| Lens to DVD | 45 | not critical | The light is parallel here |
| **DVD angle** | 60° | ±3° | Between the light and the line straight through the disc |
| **Grooves** | upright, parallel to the slit | **±1°** (setup 3: ±0.5°) | 3° makes the lines of setup 2 twice as wide |
| DVD grooves | 740 nm apart, curved, 51 from the middle of the disc | | Cut the piece from the outer edge |
| Hole in front of the phone | 1.5 | ±0.5 off centre | Uses only the sharp middle of the phone's lens |
| DVD to the hole | 8 | | |
| Light height above the base | 70 | 69-72 | The camera hood touches from 73 |
| Phone focus | locked on "far" | | The lens slide does the focusing |

Size of the base: 245 × 121 × 13. Print: about 528 g of PETG for everything, about 452 g without the camera parts, before supports.

## 4. How exact are the wavelengths? (simulated)
Error at lines that were **not** used for the calibration, setup 2, phone lens with 1 % distortion:

| Calibration | 500 nm | 589 nm | 611 nm | 656 nm |
|---|---|---|---|---|
| Mercury lamp, distortion ignored | 0.05 | 0.09 | 0.37 | **1.9** |
| Mercury lamp, distortion included | 0.001 | 0.002 | 0.009 | 0.05 |
| **Mercury + neon, distortion included** | 0.002 | under 0.001 | 0.001 | 0.001 |

- Mercury has no line in the red. **Always add the neon lines 585.2 and 640.2 nm** (an orange indicator light, seen from outside).
- [The app](../code/spectrum_app/README.md) includes the distortion by itself.
- One photo to the next: 0.002-0.012 nm, if nothing moves.

60 simulated instruments, each with random mistakes in every part, calibrated with mercury + neon:

| | Line width, middle | 9 of 10 are below | Wavelength error, middle | 9 of 10 are below |
|---|---|---|---|---|
| Setup 1, careful build | 0.67 nm | 0.79 nm | 0.03 nm | 0.04 nm |
| Setup 1, rushed build | 0.88 nm | 1.09 nm | 0.03 nm | 0.07 nm |
| Setup 2, careful build | 0.28 nm | 0.32 nm | 0.02 nm | 0.03 nm |
| Setup 2, rushed build | 0.38 nm | 0.48 nm | 0.04 nm | 0.09 nm |

In setup 2, 5 of the 60 rushed builds lost a lamp line and could not be calibrated. The real device will be worse than these numbers: dust, stray light, ghost images and photo processing are not in the simulation.

## 5. What if something is wrong? (line width at 546 nm)
| Mistake | Setup 1 (0.51) | Setup 2 (0.22) |
|---|---|---|
| Slit 0.2 / 0.3 instead of 0.1 | 0.59 / 0.78 | 0.27 / 0.37 |
| Lens 10 out of focus | 0.50 | 0.22 |
| DVD angle 3° off | 0.47 | 0.21 |
| Grooves turned 1° / 3° | 0.53 / 0.68 | 0.24 / 0.44 |
| DVD bent, radius 1 m / 0.3 m | 0.63 / **1.53** | 0.25 / **0.60** |
| No hole plate | 0.80 | 0.33 |
| Phone rolled 2° | 0.68 | 0.28 |
| Phone focused at 0.5 m instead of far | **1.86** | **0.76** |
| Phone blurs 6 pixels instead of 3 | 0.80 | 0.33 |

**Watch these three: the phone's focus, a flat DVD piece, straight grooves.** The DVD angle and the lens position hardly matter.

What moves after the calibration (biggest error, then after the correction with the green mercury line):

| Movement | Setup 1 | Setup 2 |
|---|---|---|
| Phone turns 0.06° | 0.77 → 0.005 nm | 0.37 → 0.002 nm |
| DVD turns 0.2° | 1.30 → 0.04 nm | 0.58 → 0.24 nm |
| Lens slips 0.1 | 0.25 → 0.01 nm | 0.13 → 0.05 nm |
| 5 °C warmer | 0.22 → 0.03 nm | 0.22 → 0.10 nm |

So: photograph the mercury lamp in **every** session, use the timer, and don't touch the phone in between.

## 6. Limits
- **Setup 2 is a risk:** the simulation doesn't know how bright the DVD's second rainbow is. Test it with cardboard before buying the print.
- In setup 2 a faint third rainbow can put false mercury lines near 607.0 and 653.7 nm. The app marks them.
- The red hydrogen line (656 nm) is at the very edge of setup 2.
- Phone blur (3 pixels), lens distortion (1 %) and all phone positions in the model are guesses.
- The app works for setups 1 and 2 only. Setup 3 needs its own calibration, because one photo shows only a small part of the spectrum.

## 7. Safety
- Never point it at the Sun, a laser or a germicidal UV lamp.
- Keep lamps at least 20 cm away from the slit: a hot bulb softens the plastic and can loosen the blades. Flames only in a school lab with a teacher, at least 40 cm away.
- Blades and cut discs are sharp: tape the edges you don't use, wear gloves and safety glasses.
- Never leave the loose lens in sunlight. Never open a lamp or a power strip.
- Someone qualified should check the design before use.

## 8. Before printing
- [ ] Rainbow 2 is bright enough in a cardboard test
- [ ] Phone: main lens to the phone's end (guess 15), to the long edge (guess 13), camera bump (guess 1.5), thickness, width
- [ ] Lens: real width, and thickness in the middle (guess 7.9)
- [ ] Camera board size and holes (guess 38 and 34), only for setup 3
- [ ] Put the real sizes into the model and export new plates. The files in [cad/](../cad/) still use the guesses
