# How a DVD spectrometer works (physics model + predictions)

Full background: [source-guide.md](source-guide.md). This file is **my model for v1**: formulas, my numbers, and later the measured values next to them.
Rule: fill "my prediction" **before** building. Fill "measured" after. Never edit a prediction afterwards; add a note instead.

## v1 geometry (the numbers I plan to use)
| Symbol | Meaning | Value |
|---|---|---|
| d | DVD track pitch | 0.74 µm (nominal; I measure it in Q9) |
| m | order | 1 |
| w | slit width | ___ mm (start 0.2) |
| L | slit → grating distance (no lens in v1) | ___ mm (start 250) |
| f₂ | phone main-camera real focal length | ___ mm |
| p | phone pixel size (in the mode I shoot) | ___ µm |
| D | phone camera aperture diameter = f₂ / f-number | ___ mm |
| Light | hits the grating at normal incidence (θᵢ = 0) | |

## 1. Grating equation
At normal incidence: d sin θₘ = mλ. In general: d (sin θᵢ + sin θₘ) = mλ.

**Worked example:** λ = 546.1 nm → sin θ = 0.5461 / 0.74 = 0.738 → θ ≈ 47.6°.

## 2. Dispersion (where colours land)
dθ/dλ = m / (d cos θ). At 589 nm: θ = 52.7°, cos θ = 0.606 → 2.23 × 10⁻³ rad/nm (0.128 °/nm).
On the sensor: linear dispersion = f₂ · dθ/dλ (µm per nm). Divide by p → pixels per nm.

## 3. Resolution: each limit separately
Resolution = the smallest Δλ I can separate. Several things blur a line; each gives its own Δλ.

| Limit | Physics | Formula |
|---|---|---|
| Grating (diffraction) | N lines illuminated | Δλ = λ / (mN); in v1 the camera aperture D decides how much grating is used |
| Slit | the slit has an angular width w/L seen from the grating | **derive it** (Check A) |
| Pixels | need ≈ 2 pixels per resolution element (Nyquist) | Δλ ≈ 2p / (f₂ · dθ/dλ) |
| Lens / focus / track curvature | hard to model | measure it (compare predicted vs measured width) |

**Check A (do this yourself, don't trust the guide):** the guide uses Δλ_slit ≈ w / (f · dθ/dλ) "ignoring small geometric factors".
Differentiate the grating equation with λ fixed: how does a small change in incidence angle dθᵢ change the output angle dθₘ? Then redo the guide's example (w = 0.1 mm, f = 100 mm, 589 nm). Is the factor really "small" for a DVD at θ ≈ 50°? Does the sodium doublet (0.6 nm) still split?
Hint: the answer becomes surprisingly simple; cos θₘ cancels.

**Combining limits:** if each blur is roughly Gaussian, widths add in quadrature: Δλ_total ≈ √(Δλ₁² + Δλ₂² + …). Ask yourself: is a slit image Gaussian? When is this rule only rough?

## 4. Calibration (pixels → nm)
Fit known lines (NIST) vs their pixel centres. Quadratic first. Residuals show how good the fit is; a line **not** in the fit shows honest accuracy.
Line centre precision from a Gaussian fit is roughly σ_centre ≈ (line width) / (signal-to-noise). So precision can be **much better** than resolution.

## 5. Temperature
Polycarbonate expands α ≈ 7 × 10⁻⁵ /K, so d changes and every line shifts by Δλ ≈ λ · α · ΔT.

**Worked example (mentor, 2026-12-20; re-derive it yourself):** Δd = d·α·ΔT = 740 nm × 7×10⁻⁵ × 1 K ≈ 0.05 nm per K. At a fixed pixel (fixed θ), λ = d sin θ / m, so Δλ/λ = Δd/d = α·ΔT → at 546.1 nm: ≈ 0.038 nm/K; ΔT = 5 K → ≈ 0.19 nm.
The error is **proportional to λ** (a scale error, not an offset).
Open questions: does the refractive index of polycarbonate (dn/dT) matter at normal incidence? Is d-drift bigger or smaller than drift from the phone mount rotating by 1 mrad? What thermometer resolution do I need to correct to 0.02 nm? Is the grating at room temperature when the lamp is close?

## Predictions (fill before building)
| # | Quantity | How | My prediction | Measured | ± | Agree? |
|---|---|---|---|---|---|---|
| Q1 | θ for Hg 404.7, 435.8, 546.1 nm and for 700 nm | §1 | | | | |
| Q2 | Camera tilt that puts 400–700 nm centred in the frame; does it all fit in your phone's field of view? | §1 + phone FOV | | | | |
| Q3 | Pixels per nm at 546 nm on your phone | §2 | | | | |
| Q4 | Slit limit Δλ for w = 0.2 mm, L = 250 mm (after Check A) | §3 | | | | |
| Q5 | Grating limit Δλ with your camera aperture D (how many lines does D cover?) | §3 | | | | |
| Q6 | Pixel limit Δλ | §3 | | | | |
| Q7 | Expected FWHM of Hg 546.1 nm (combine Q4–Q6). Which limit dominates? | §3 | | | | |
| Q8 | Expected calibration RMS residual (guess + reason) | §4 | | | | |
| Q9 | Laser track-pitch test: θ you expect for your laser; uncertainty in d if θ is ±1° | d = λ / sin θ; propagate | | | | |
| Q10 | Line shift for a 5 K room-temperature change at 546 nm. Bigger or smaller than Q7? Does it matter? | §5 | | | | |

## Checks before trusting the predictions
- Units: every Δλ in nm, every angle in radians inside formulas.
- Q4 vs the slit **width you can actually make**: can you measure a 0.1 mm gap? How? (hint: you own calipers soon; or diffraction of a laser through the slit itself)
- Q7: which single change to the build would improve the dominant limit most? That's your v2 decision.
- The phone must **focus on the slit** at distance L, not at infinity. Can your phone focus at 25 cm? What does a collimator lens change here?
