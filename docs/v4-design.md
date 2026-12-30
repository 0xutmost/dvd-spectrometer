# v4 design: longer lens and hole plate (2026-12-29)

> **Old version, kept for the history.** Its ideas live on as setup 1 of the 3-in-1: [spec-sheet.md](spec-sheet.md).

**Everything here is calculated or simulated. Nothing is built or measured yet.**
v4 = [v3](v3-design.md) with a longer lens, a small hole in front of the phone and a longer focus slide. All sizes in mm.
(In [v3-prep.md](v3-prep.md), "v4" meant a linear CCD detector. That idea is now a later version.)

## 1. Why v4
No blur number is published for the Galaxy A05s camera, but DXOMARK lists "low level of detail in photos" and "autofocus instabilities". So v4 is designed for a phone that blurs.

| Change | v3 | v4 | Why |
|---|---|---|---|
| Lens | f = 100 | **f = 150, Thorlabs LA1433-A, 25.4 wide** | The slit looks thinner |
| In front of the phone | 5 hole | **Removable plate with a 1.5 hole** | Uses only the middle of the phone's lens |
| Focus slide | ±10 | **20 towards the slit, 10 away** | Lock the phone's focus on "far", then focus with the lens |

## 2. Characteristics
| | Simulation | Expected on the real device (estimate) |
|---|---|---|
| Resolution, 2 pixels of phone blur | 0.47 nm (v3: 0.67) | 0.5-0.8 nm |
| Resolution, 4 pixels of phone blur | 0.61 nm (v3: 1.07) | 0.5-0.8 nm |
| Accuracy at 589 nm | 0.02 nm | 0.1-0.2 nm |
| Accuracy at 656 nm, mercury lines only | 0.17 nm | add one known red line |
| Precision, nothing moved | 0.005-0.015 nm | 0.02-0.1 nm |
| Range | 400-700 nm | same |
| One pixel | 0.244 nm | same |
| Light | 21 % of v3 | exposures about 5 times longer |

**Assumption to test:** the blur shrinks with the hole size squared. If it shrinks less, 4 pixels of blur gives about 0.75 nm.
**Test:** photograph the 546.1 nm line with and without the hole plate, and compare the widths.

## 3. Numbers to keep
| What | Value | OK range |
|---|---|---|
| Slit | 0.1 × 5 | 0.05-0.15 wide |
| Slit to lens, **flat side to the slit** | 147 | ±10 |
| Lens to DVD | 45 | 45-60 |
| DVD angle | 47.6° | ±3° |
| DVD grooves | upright, parallel to the slit | ±1° (corrected 2026-12-30: 3° widens the lines to about 0.7 nm) |
| DVD to phone lens | 8 | 6-14 in the 3D model |
| Hole in front of the phone | 1.5 | centred on the phone's lens to about 0.3 |

Positions from above (lens = 0, 0; light along z): slit (0, -147), DVD (0, 45), phone lens (5.9, 50.4), white light reaches the phone's plane at (0, 56.9).

If something moves after calibration, the errors are the same as in [v3](v3-design.md), section 7. So: mercury lamp photo in every session.

## 4. Printed parts (PETG, before supports)
| Part | Weight |
|---|---|
| Lid | 122 g |
| Base, 237 × 137 × 13 | 118 g |
| DVD and phone block | 88 g |
| Slit holder | 44 g |
| Lens holder | 41 g |
| Blade clamp | 9.7 g |
| DVD clip | 4.6 g |
| Lens ring | 1.8 g |
| Small-hole plate | 0.4 g |
| **Total** | **about 429 g**, 3 plates on a 256 × 256 bed |

- The base does **not** fit straight on a 220 bed.
- Cheaper: lid from stiff black card and base from plywood. Then only about 189 g is printed.

## 5. Parts to buy and cost
| Part | Amount | Price |
|---|---|---|
| Thorlabs LA1433-A | 1 | $37.71 (shop page, 2026-12-29) |
| DVD-R | 2 | ~$1-2.50 (estimate) |
| Razor blades | 2 | ~$0.50-1 (estimate) |
| M3 × 10 screws / M3 × 8 screws / M3 heat-set inserts | 8 / 8 / 16 | ~$5-10 (estimate) |
| PETG, 429 g | | ~$7-11 at $15-25 per kg (estimate) |
| **Total if I pay only for the filament** | | **~$51-62 + lens shipping** |

A print service costs more: ask for a price for 429 g. Lens shipping is unknown: check it in the cart.

## 6. Measure before printing
- [ ] Phone lens to the phone's end (guess: 15) and to the long edge (guess: 13)
- [ ] Camera bump (guess: 1.5), and which ring is the main camera
- [ ] Real lens: thickness in the middle (calculated: 3.1) and at the edge
- [ ] Printer bed size
- [ ] The small-hole plate must sit snugly in the block. Not tested yet

## 7. How to use it
1. Lock the phone: focus "far", fixed exposure, ISO and white balance.
2. Slide the lens until the green 546.1 nm line is as thin as possible. Tighten the screws.
3. Compare the line with and without the hole plate. Keep whichever is sharper.
4. Mercury lamp photo, then the sample, then the mercury lamp again. Don't touch the phone in between.

Safety: tape the backs of the blades, wear glasses when cutting the DVD, never point it at the Sun.

## 8. Still open (I decide)
- [ ] Write v4, the phone and 47.6° in [decisions.md](decisions.md), with my own reasons
- [ ] How do I set and check the 0.1 mm slit gap?
- [ ] How do I clamp the phone so it can't turn by 0.06°?
- [ ] Predictions Q1-Q10 for v4 in [how-it-works.md](how-it-works.md) **before** building
