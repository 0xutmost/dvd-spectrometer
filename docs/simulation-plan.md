# Simulation plan (simulate → predict → build → compare)

Goal: find the build that gives the **best precision for a low budget**, using simulation first, then test each claim on hardware.

## 0. First decide: which number is "precision"?
| Metric     | Meaning                                           | Measured by                                | Limited mostly by                        |
| ---------- | ------------------------------------------------- | ------------------------------------------ | ---------------------------------------- |
| Resolution | Smallest Δλ between two lines that I can separate | FWHM of one line                           | slit, grating, pixels, optics (hardware) |
| Precision  | How repeatable one line centre is                 | σ of centre over many photos               | noise, averaging, drift                  |
| Accuracy   | How close to the true λ                           | error on a line **not** in the calibration | calibration model, drift, systematics    |

My headline metric: ___ (decide; it changes what you optimise)

## Order of work before the parts arrive
| Step | Type         | Output                                                            | Done when                                              |
| ---- | ------------ | ----------------------------------------------------------------- | ------------------------------------------------------ |
| 1    | Hand         | Q1–Q10 + Check A + lens questions in how-it-works.md              | every prediction has a number and a unit               |
| 2    | Free build   | 30-min prototype (home DVD/CD, cardboard, CFL) + dark/flat frames | real noise numbers in section 3                        |
| 3    | Code S1      | forward model → fake photo / 1D spectrum                          | positions = grating eq, width = Check A                |
| 4    | Code S2      | analysis pipeline (peaks, fit, calibration)                       | recovers true λ from noise-free data                   |
| 5    | Code S3      | Monte Carlo                                                       | σ falls as 1/√N                                        |
| 6    | Code S4 + S6 | sweeps + lens configs + tolerances                                | decision matrix filled; v1 design + lens choice frozen |
| 7    | Check        | re-check after 24 h                                               | order the rest the same day                            |

## 1. Simulation ladder (each level must pass its check before the next)
| Level                     | What it does                                                                                                                                                            | Check against (analytic)                                      |
| ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| S1 Forward model          | true spectrum → slit blur → θ(λ) via grating eq → pixel position through camera lens → pixel binning → noise (shot, read, 8-bit quantisation, saturation) → 1D spectrum | line positions = grating equation; FWHM = your Check A result |
| S2 Analysis               | peak find → Gaussian fit → calibration fit (quadratic **and** physics model) → validation line                                                                          | noise-free input gives back the true λ to ~0                  |
| S3 Monte Carlo            | run S1+S2 many times with new noise → σ and bias of each λ                                                                                                              | σ ∝ 1/√(photons), ∝ 1/√(frames)                               |
| S4 Sweeps                 | vary one parameter at a time (w, L, frames, number of calibration lines, fit model, drift, JPEG/gamma, exposure)                                                        | find the optimum and *explain* it with a formula              |
| S5 (optional) Wave optics | FFT of a finite grating aperture → line shape                                                                                                                           | R = mN                                                        |

## 2. Hypotheses to test (sim first, then hardware)
| #   | Hypothesis (write it in your own words before testing)                                  | Sim result | Hardware result |
| --- | --------------------------------------------------------------------------------------- | ---------- | --------------- |
| H1  | Best slit width for **precision** is not the same as best slit width for **resolution** |            |                 |
| H2  | Averaging N frames improves σ as 1/√N, until some floor                                 |            |                 |
| H3  | Physics-model calibration beats a quadratic between the calibration lines               |            |                 |
| H4  | A calibration line in every photo removes most drift                                    |            |                 |
| H5  | (your own)                                                                              |            |                 |

## 3. Sim parameters I must measure on real hardware (don't invent them)
| Parameter                      | How to measure                                   | Value |
| ------------------------------ | ------------------------------------------------ | ----- |
| Phone read noise + dark level  | dark frames, slit covered                        |       |
| Phone gain (signal per photon) | photon transfer: variance vs mean of flat frames |       |
| Real line shape                | CFL line from the 30-min prototype               |       |
| Drift per hour                 | same line, photo every 5 min                     |       |

## 4. Lens decision: none, one or two? (S6)
Decide with numbers, not by feel. Compare configurations on the **same** figure of merit, with **realistic beginner errors** included.

### Configurations
| Config | Optics                                                 | Detector                    |
| ------ | ------------------------------------------------------ | --------------------------- |
| C0     | No lens: slit at distance L, phone focused on the slit | phone                       |
| C1s    | Collimator = single cheap lens (magnifier)             | phone (focus at ∞)          |
| C1a    | Collimator = achromat (or binocular objective)         | phone                       |
| C2     | Collimator + focusing lens                             | bare sensor / Pi HQ (later) |

### Error models each lens adds (derive or look up; one row = one function in code)
| Error | Physics | Scales with | Model as |
|---|---|---|---|
| Slit not at focus (by δ) | beam not parallel | δ, D/f | extra angular spread → Δλ |
| Chromatic focal shift | n(λ) of glass; Δf ≈ f/V (Abbe number V) | f, V | δ that depends on λ |
| Spherical aberration | edge rays focus shorter | (D/f)³ roughly | extra blur |
| Lens/grating tilt | incidence angle θᵢ ≠ 0 | angle | shift + change in Check A width |
| Aperture mismatch / vignetting | beam wider than camera pupil | D_beam / D_camera | lost light → lower SNR |

### Tolerance Monte Carlo (the key step)
Best-case numbers lie. Sample my real build errors, e.g. slit position ±1 mm, tilt ±1°, focal length ±2 %, and run S1–S3 for each config many times. Compare the **distribution** (median and worst 10 %), not the best case.

### Decision matrix (fill after the sweeps; I set the weights)
| Criterion | Weight | C0 | C1s | C1a | C2 |
|---|---|---|---|---|---|
| Main metric (sim, median) | | | | | |
| Main metric (worst 10 %) | | | | | |
| Light / SNR | | | | | |
| Sensitivity to alignment errors | | | | | |
| Cost (USD) | | | | | |
| Time to get parts | | | | | |
| Build difficulty | | | | | |
