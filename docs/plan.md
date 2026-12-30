# Plan - P1.1 DVD Spectrometer

Problem: I want to measure the wavelengths in a light source (lamps, LEDs, the Sun, flames) with error bars, but a real spectrometer costs hundreds of dollars. A DVD's data tracks are a diffraction grating (d ≈ 0.74 µm), so a phone + a piece of DVD + a slit can become a real, calibrated instrument for a few dollars.

**Changed 2026-12-30: building the 3-in-1.** Numbers: [spec-sheet.md](spec-sheet.md). Parts: [bom/README.md](../bom/README.md). Reasons: [decisions.md](decisions.md). The success tests and risks below still count; the v1 goal, the diagram and the timeline are the old plan.

Goal (v1): a light-tight cardboard spectrometer (slit → peeled-DVD transmission grating → phone camera with locked settings) plus a Python script that turns a photo into a calibrated spectrum (intensity vs wavelength, with uncertainties).

Focus (2026-12-17): highest precision I can get on a low budget, **simulation first**: see [simulation-plan.md](simulation-plan.md).

Later versions (not now): v2 = achromatic collimator lens; v3 = dedicated detector (options: USB webcam, Raspberry Pi HQ / Camera Module 3, mono astro camera, or a TCD1304 linear CCD + STM32 as my own electronics); temperature logging with DS18B20 on a Pico/ESP32; then the resolution study / paper (see [source-guide.md](source-guide.md)).

Budget: v1 ≤ ___ USD (guide estimate: $5–20). *You decide.*
Deadline: ___ *You decide* (CPU competition is Jan 18; P0.1 is still in the Hands lane).
Parts mode: use home / local shops first; almost nothing needs AliExpress for v1.

## Success test (measurable)
Thresholds are blank on purpose: set each one **from your prediction** in [how-it-works.md](how-it-works.md), not by guessing.

| # | Test | Pass if | How I measure |
|---|------|---------|---------------|
| 1 | Lines visible | CFL shows ≥ ___ separate lines, Hg 435.8 and 546.1 nm clearly separated | Photo with locked settings |
| 2 | Calibration | RMS residual of the fit ≤ ___ nm (prediction Q8) | Python fit on CFL lines |
| 3 | Honest accuracy | A line **not used** in the fit (laser, Na 589, or Hg 577/579) is within ___ nm of the true value, and within its own error bar | Validation photo |
| 4 | Resolution | FWHM of Hg 546.1 nm ≤ ___ nm (prediction Q7) | Gaussian fit width × 2.355 |
| 5 | Repeatability | Same line, 10 photos (camera re-mounted between sets): scatter ≤ ___ nm | Std dev of fitted centre |
| 6 | Track pitch | d measured with a laser, with uncertainty; compare with 0.74 µm | d = λ / sin θ |
| 7 | Cost | ≤ budget | bom.csv |

## Block diagram
```
LIGHT
[source: CFL / LED / daylight on white paper]
   │
   ▼
[slit: 2 razor blades, w ≈ 0.1–0.3 mm]
   │  distance L ≈ 20–30 cm (no lens in v1)
   ▼
[DVD transmission grating, cut from outer edge]
   │  1st order at θ ≈ 33°–71° (violet → red)
   ▼
[phone camera, tilted, locked exposure/ISO/focus/WB]
   │
DATA
   ▼
photo (+ dark frame) ──► Python: rows → 1D spectrum ──► peaks + Gaussian fits ──► pixel→λ calibration ──► spectrum ± errors
```
No electronics and no mains wiring in v1. The CFL is a normal lamp in a normal certified socket/lamp holder.

## Key ideas (I must be able to explain these)
- Grating equation, and why only m = 1 exists for a DVD.
- Dispersion (where colours land) vs resolution (how close two lines can be) vs precision (how exactly I locate one line). Three different things.
- Why the phone's auto settings ruin intensities, but not wavelengths.
- Why validation must use a line that is not in the calibration fit.

## Risks
| Risk | Effect | What we do |
|------|--------|-----------|
| DVD layers don't separate cleanly | No clear grating | Use 2–3 discs, DVD-R works best; CD as backup grating |
| Phone moves between photos | Calibration lost | Rigid holder; CFL photo in every session; tape marks |
| Stray light / reflections | Fake bumps, low contrast | Black inside, dark frame subtracted |
| Saturated peaks | Wrong centres, wrong widths | Lock exposure; check max pixel < 250 |
| Mistaking CFL phosphor lines for Hg lines | Bad calibration | Check each line against NIST before using it (hint: the green region has more than one line) |
| Razor blades / craft knife | Cuts | Cut away from hands, tape blade backs, keep blades in a box |
| Sun | Eye damage | Never point at the Sun; use daylight from white paper / sky |
| Laser (for test 6) | Eye damage | < 5 mW only, beam at table height, watch reflections off the shiny disc |
| Broken CFL | A little mercury | Air the room, don't vacuum, collect with card + tape |

## Smallest working version (do this FIRST, about 30 min)
A piece of DVD (or CD) taped over the phone camera, looking through a cardboard tube with a slit at the far end, pointed at a CFL. **Pass:** I see separate sharp coloured lines (not a smooth rainbow). If yes → build the real box. If no → fix the grating first.

## What to order the day the design is checked
Almost everything is local or at home. Fill [bom.csv](../bom/bom.csv); order in the same batch as the Tier 0 order.
- Local / home: DVD-R ×2–3, black card, razor blades, packing tape, black matte paint or tape, CFL bulb.
- Uzum / electron.uz: phone holder or small tripod; laser pointer (< 5 mW) for test 6.
- **Decision for you:** order the v2 achromatic lens (AliExpress, slow) now so it's here when v1 is done, or wait until v1 works?

## Brain lane while waiting (or while P0.1 is in Hands)
1. Do the predictions Q1–Q10 in how-it-works.md (fill the "my prediction" column).
2. Write the analysis script in `code/` and **test it on a fake spectrum** (Gaussians at known pixels + noise) before you have real photos. If it can't find fake lines exactly, it won't find real ones.
3. Read Feynman Vol. 1 ch. 29–30; Taylor ch. 3 (propagation of errors).
4. Download Hg lines from NIST (404–580 nm) into `code/lines_hg.csv`.

## Timeline – 3D-printed build, done by 2027-01-10
**Re-dated 2026-12-24:** parts not ordered yet. New dates: first light Jan 6, tests 1–4 on Jan 8 and Jan 11, tests 5–7 and docs Jan 19–20. The table below is the original plan.
One printed body for both versions: v1 = lens holder empty (slit at L), v2 = lens in. Parts ordered online 2026-12-20; fallback lens = magnifier.
| Day | Physics / code | CAD / print | Hands |
|---|---|---|---|
| Dec 20 | Phone check | Find a printer | Order parts; 30-min prototype + dark/flat frames |
| Dec 21 | Check A, Q1–Q4 → L, f, θ_cam | Layout sketch (2D, rays) | – |
| Dec 22 | Q5–Q10, thresholds | **Layout check**; CAD base plate, slit holder, grating mount | – |
| Dec 23 | Code S1 | CAD lens holder, phone clamp, cover; **fit-test print** (lens ring, insert, blade slot) | – |
| Dec 24 | Code S2 | Fix tolerances (rev B); print main parts | – |
| Dec 25–26 | S2 on prototype photos | Print cover + baffles | Inserts, assemble, paint inside |
| Dec 27–28 | Calibrate v1 | – | Align (slit ∥ tracks), first light, **v1 tests 1–7** |
| Dec 29–31 | Monte Carlo with real noise | Reprint fixes if needed | Mount lens (or magnifier), focus, **v2 first light** |
| Jan 1–2 | – | – | Break |
| Jan 3–6 | v2 measured vs predicted, uncertainties | – | **v2 tests 1–7** (+ temperature if time) |
| Jan 7–8 | Buffer | Buffer | Buffer |
| Jan 9–10 | – | Export STEP/STL, renders | **Document**: README, photos, reflection, portfolio picks |
Critical path: printer access → fit test → main print. If no printer by Dec 23: cardboard on a rigid board, printed body later.

## Roadmap and todo
- [ ] **1 Idea** – line in 01_IDEAS.md (size, interest)
- [ ] **2 Design**
  - [ ] Answer the open questions below
  - [ ] Fill predictions Q1–Q10 in how-it-works.md
  - [ ] Set the success-test thresholds from the predictions
  - [ ] Sketch the box (top view with angles and distances) in cad/notes.md
  - [ ] BOM in bom.csv (in stock / to find)
- [ ] **2b Simulate** – S1–S4 in [simulation-plan.md](simulation-plan.md); choose the build from the sweeps
- [ ] **3 Check** (after 24 h, or someone else): re-check every number; write notes in decisions.md
- [ ] **4 Order / collect parts**
- [ ] **5 Prototype** – smallest working version (tube + DVD on phone + CFL)
- [ ] **6 Build** – rigid box, razor slit, phone mount; analysis script on real photos
- [ ] **7 Test** – success tests 1–7, measured vs predicted table with uncertainties
- [ ] **8 Document** – README, photos, reflection, portfolio picks

## Open questions (answer before Design is done)
1. **Why this project, for you?** Portfolio piece, IYPT 2027 Problem 2, the JEI paper, or all three? (Changes how far v1 needs to go.)
2. **Phone:** model? Does it have Pro/manual mode and RAW (DNG)? Find its main-camera focal length (real mm, not "26 mm equivalent"), pixel size and resolution. You need these for Q3, Q5, Q6.
3. **Calibration sources:** do you have a CFL or fluorescent tube? Can the school lab lend a hydrogen or mercury spectrum tube?
4. **Lanes:** is P0.1 still your Hands project? v1 needs no soldering; do you want the spectrometer prototype as a one-evening side build, or wait until P0.1 is done?
5. **First grating:** start with a DVD (transmission, more dispersion) or a CD (easier angles)? Why?
6. **Budget and deadline** for v1.
