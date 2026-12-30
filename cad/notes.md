# CAD / mechanical design

## Files (2026-12-30)
| File | What |
|---|---|
| `3in1_spectrometer.step` | The 3-in-1 as one assembly, for Onshape, FreeCAD and others. All sizes: [spec-sheet.md](../docs/spec-sheet.md) |
| `3in1_print-plate-1.3mf` | Base plate, blade clamp, lens ring, DVD clip, camera plate and hood, small parts |
| `3in1_print-plate-2.3mf` | Lid, slit, lens and DVD holders, both phone holders, camera carriage. The DVD holder needs supports |
| `old_v3_spectrometer.step` | The v3 body, kept for the history |

**Don't print the plates as they are.** Phone, lens and camera sizes in them are partly guesses: measure first (list in the spec sheet, section 8), change the model, export again. Bed 256 × 256 mm, black PETG. Someone qualified should check the design before use.

---

# Old notes: v1 (cardboard, no lens)

## Design order (each step needs the one before)
| # | Design item | Depends on | Output |
|---|---|---|---|
| 1 | Measure the phone | ruler/calipers | table below |
| 2 | Optical layout, top view, to scale | Q1, Q2, Q4, phone FOV | drawing with L, θ_cam, ray lines for 400/546/700 nm and the zero order |
| 3 | Slit holder | w, slit height | drawing |
| 4 | Grating holder | phone lens position, track direction | drawing |
| 5 | Phone mount | θ_cam, phone size, lens position | drawing |
| 6 | Light-tight box + baffles | 2–5 | box net (unfolded template), printable 1:1 |
| 7 | Design review | all | checklist below |

## 1. Phone measurements
| Quantity | Value |
|---|---|
| Phone width × height × thickness (mm) | |
| Main camera lens centre: distance from top edge / side edge (mm) | |
| Camera bump height (mm) | |
| Other lenses next to it (which one is the main?) | |
| Horizontal field of view (deg) | |
| Closest focus distance (mm) | |

## 2. Layout parameters (fill from how-it-works.md)
| Parameter | Value | Why this value |
|---|---|---|
| L (slit → grating) | | |
| w (slit width) | | |
| Slit height | | |
| θ_cam (camera axis vs slit–grating line) | | |
| Grating window size | | |
| Where the zero-order beam ends | | |

## Design review checklist (Check stage)
- [ ] DVD tracks are **parallel to the slit** (which way do the tracks run on the piece you cut?)
- [ ] Phone body does not block the light path from slit to grating
- [ ] Whole 400–700 nm range inside the camera FOV (drawn rays)
- [ ] Zero-order light hits matte black and cannot reflect into the camera
- [ ] Phone can focus at distance L
- [ ] No light leaks (test: dark frame with the box in a lit room)
- [ ] What is adjustable during alignment, and how is it locked afterwards?
- [ ] Can I swap DVD ↔ CD without moving the phone?

## 3D-printed version (decision 2026-12-20)
Printer: ___ (where? society room / school / print service) · Material: black PETG or PLA, ≥ 2 mm walls (light-tight)
| Part | Must do | Adjustable during alignment? | Lock with |
|---|---|---|---|
| Base plate | Carries everything; datum for all angles | – | – |
| Slit holder | Holds 2 razor blades, gap set with a spacer | Gap | screws / glue |
| Lens holder (v2) | Ø25 mm lens, slides along the axis to put the slit at focus | Distance (slot) | M3 screw |
| Grating mount | Rotates so tracks are parallel to the slit | Rotation | M3 screw / glue |
| Phone clamp | Holds the phone at θ_cam, camera on the axis | Small angle | M3 screw |
| Cover + baffles | Light-tight, zero-order beam dump | – | – |
Rules: M3 heat-set inserts; print a fit test (lens ring, insert hole) before the full print; layout sketch first, parts around it.
