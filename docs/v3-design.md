# v3 design: the facts that matter (2026-12-29)

> **Old version, kept for the history.** What I am building now: [spec-sheet.md](spec-sheet.md).

**Everything here is calculated or simulated. Nothing is built or measured yet.**
Simulation: `code/spectrometer_sim/ray_sim.py` (experiments 7 and 8). CAD reference: `cad/old_v3_spectrometer.step` (exported Dec 28). All sizes in mm.

## 1. The design in one line
Lamp → slit (0.1 mm) → lens (f ≈ 100) → peeled DVD-R turned 47.6° → phone 8 mm behind it, parallel to the DVD.

- The lens makes the light parallel, so the phone focuses at **infinity**.
- The light goes **through** the clear DVD piece. Its grooves (740 nm apart) turn each colour by a different angle.
- White light goes straight on into a dark pocket, not into the phone.

## 2. What changed from the older plan
| Part | [v3-prep.md](v3-prep.md) and older notes | Now | Why |
|---|---|---|---|
| Angle of light on the DVD | 0° | **47.6°** | Line width 0.50 instead of about 0.75 nm; costs about half the light |
| Detector | USB camera (mentor's pick) | **Phone, Galaxy A05s** | I already have it, and 400-700 nm fits |
| Lens | Achromat, f = 100-150 | **Any clean glass lens, f ≈ 100** | Same line width as an achromat in the simulation |

## 3. Numbers to keep
| What | Value | OK range | If it is wrong |
|---|---|---|---|
| **Slit width** | 0.1 | 0.05-0.15 | Lines get wider: 0.2 → 1.0 nm, 0.3 → 1.5 nm |
| Slit height | 5 | 3-8 | Less light, or more stray light |
| **Slit to lens** | the lens's focal length (97 for the LA1509-A) | ±3 | Fine up to 5 off; 10 off → about 0.6 nm |
| Lens to DVD | 45 | 45-60 | Not critical, the light is parallel. Below 45 the parts touch |
| **DVD angle** | 47.6° | ±3° | Width 0.46-0.52 nm, and the spectrum still fits |
| DVD grooves | upright, parallel to the slit | ±1° (corrected 2026-12-30: grooves are curved) | The spectrum moves up or down by about 40 px per degree |
| DVD to phone lens | 8 | 5-20 | Further away needs a bigger clean DVD window |
| Clean DVD window | 10 wide × 8 high | at least 6 × 3 at 8 mm, 11 × 4 at 20 mm | Blue and red get cut off first |
| Light height above base | 45 | 38-50 | Must fit the phone's camera height |

**Slit width and focal length decide how sharp the lines are. Stiffness decides how correct the wavelengths are.**

## 4. Positions, seen from above
Lens = (0, 0). Light travels along z, x is sideways.

| Point | x | z |
|---|---|---|
| Slit | 0 | -97 (minus the focal length) |
| Lens | 0 | 0 |
| DVD centre | 0 | 45 |
| Phone lens | 5.9 | 50.4 |
| White light reaches the phone's plane | 0 | 56.9 |

White light passes only **8.8 mm** from the phone lens, so the dark pocket and the small hole (5 mm) in front of the phone are not optional.

| Colour | Leaves the DVD at (0° = straight at the phone) |
|---|---|
| 400 nm | -11.4° |
| 435.8 nm | -8.6° |
| 546.1 nm | 0.0° |
| 656.3 nm | +8.5° |
| 700 nm | +12.0° |

## 5. Lens
| Lens | Line width | Light | Slit to lens |
|---|---|---|---|
| f = 75 | 0.67 nm | 178 % | 74 |
| **f = 100** | **0.50 nm** | 100 % | 97-99 |
| f = 125 | 0.40 nm | 64 % | 123 |
| f = 150 | 0.34 nm | 45 % | 148 |

- **Final choice: Thorlabs LA1509-A**, f = 99.7 ± 1 %, 25.4 wide, **flat side to the slit**.
- **To start: glass magnifier, 50 wide** (Maped 039100). Its focal length is not printed; my guess is about 83, which would give 0.6 nm.
- **Measure the focal length before printing.** The holder slides only ±10, so another focal length means changing "slit to lens" in the CAD.
- Only about 5 mm in the middle of the lens is used, so that part must be clean and without scratches.

## 6. Phone
| Fact | Value | Sure? |
|---|---|---|
| Size | 168 × 77.8 × 8.8 | Published |
| Main camera | f = 3.88, f/1.8, 1.28 µm pixels in 12 MP mode | Check with `exiftool` on one of my photos |
| 400-700 nm covers | 1255 of 4096 pixels | Simulated |
| One pixel | 0.244 nm | Calculated |
| Lens to the phone's end | 15 | **Guess, measure** |
| Lens to the long edge | 13 | **Guess, measure** |
| Camera bump | 1.5 | **Guess, measure** |
| Which ring is the main camera | ? | **Check:** cover one ring at a time |

Every photo: focus at infinity, locked exposure, ISO and white balance, 1x zoom. **Check first that my camera app can do this.**

## 7. What to expect
| Question | Answer |
|---|---|
| Line width | **0.5 nm** if the phone lens is perfect, about **1.0 nm** if it blurs by 4 pixels |
| Does a slit under 0.1 mm help? | Hardly: at 0.1 mm a line is already only 2 pixels wide |
| Accuracy, 405-590 nm (simulated) | Hidden 589.3 nm line wrong by 0.05 nm or less. Goal for the real device: **below 0.2 nm** |
| Accuracy in the red, with mercury lines only | Up to **0.4 nm** wrong at 656 nm, because no known line is near it |
| Precision, nothing moved (simulated) | 0.005-0.04 nm, depending on light and blur |
| Not in the simulation | Dirt and waves in the DVD, stray light, the phone's image processing. Diffraction **is** included |

**What moves after calibration** (biggest error at 436, 589 and 656 nm):

| Change | Error | After correcting with the 546.1 nm mercury line |
|---|---|---|
| Phone turns 0.06° | 0.77 nm | 0.019 nm |
| DVD turns 0.06° | 0.27 nm | 0.004 nm |
| Both turn together | 0.51 nm | 0.021 nm |
| DVD 5 °C warmer | 0.23 nm | 0.046 nm |

So: **photograph a mercury (fluorescent) lamp in every session without touching the phone**, and always keep one known line out of the fit as the honest test. For red light, add one known red line to the calibration (for example neon 640.2 nm or hydrogen 656.3 nm).

## 8. Rules for the CAD
1. DVD and phone sit on **one stiff block**, so they can't move against each other.
2. The lens slides ±10 to focus, then two screws lock it.
3. Black material, walls at least 2 thick, no straight path for light through any gap.
4. The DVD comes out without moving the phone.
5. Make these variables: `f`, `angle`, `gap`, `light_height`, `lens_d`, `camera_end`, `camera_edge`.
6. Print small fit tests first: lens ring and one M3 insert hole.

| Reference model | Size |
|---|---|
| Base | 187 × 136 × 8 |
| Room inside the lid | 80 high |
| Lens holder | 60 wide, seat = lens + 0.4 |
| DVD piece | 36 × 32, about 0.6 thick after peeling |
| Holes | 3.4 for M3 screws, 4.0 for heat-set inserts |

## 9. Parts
| Part | Amount |
|---|---|
| DVD-R (cut from the **outer edge**, keep the clear half, wipe off the dye) | 2, one spare |
| Lens, f ≈ 100 | 1 |
| Razor blades | 2 |
| M3 × 10 screws | 8 |
| M3 × 8 screws | 8 |
| M3 heat-set inserts | 16 |
| Black PETG, or stiff black card for the base and lid | |
| Fluorescent (mercury) lamp already in a room | |

Safety: tape the backs of the blades, wear glasses when cutting the DVD, never point it at the Sun or a laser with an eye behind it.

## 10. Still open (I decide)
- [ ] Confirm phone and 47.6° in [decisions.md](decisions.md), with my own reason
- [ ] Headline metric: one number with a unit
- [ ] How do I set the 0.1 mm slit gap, and how do I check it?
- [ ] How do I clamp the phone so it can't turn by 0.06°?
- [ ] Measure: lens focal length, lens thickness, phone camera position, DVD thickness
- [ ] Redo predictions Q1-Q10 in [how-it-works.md](how-it-works.md) for v3 **before** building
