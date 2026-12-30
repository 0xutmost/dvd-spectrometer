# Build it now (home parts only)

> A simple cardboard version without a lens. The real instrument is the 3-in-1: [spec-sheet.md](spec-sheet.md), [build-guide.md](build-guide.md).

A complete v1 from things already in the house. Nothing here waits for an order.
Do the steps in order. Each one has a **Done when** line: don't move on until it is true.

## 0. Collect
| Need | Use | If you don't have it |
|---|---|---|
| Grating | Any old DVD (movie, game, driver, DVD-R). Have 2, the first may break | CD: works too, but spreads colours about half as much |
| Slit | 2 straight blades (razor or snap-off knife blades), backs taped | Two pieces of kitchen foil or stiff plastic, cut once along a metal ruler |
| Body | Stiff cardboard, black tape or black paper for the inside | Cereal box, painted or lined dark |
| Camera | Phone with Pro / manual mode | Open Camera app (Android) |
| Known lines 1 | Any fluorescent tube or energy-saving bulb already in a lamp: room, corridor, school | See the next row |
| Known lines 2 | Daylight: white paper outside the window. The Sun's spectrum has dark lines at known wavelengths | Always free |
| Known lines 3 (extra) | Orange neon indicator light in an old power strip or kettle. Only look at it, never open it | Skip |

**Safety:** never point it at the Sun. Cut away from your hands. Wear glasses when you split a disc. Never open a lamp or anything on mains power.

## 1. Five-minute look
1. Hold the disc, shiny side up, under the fluorescent lamp. Tilt it until you see colours.
2. Compare it with an LED lamp or a phone torch.

**Done when:** the fluorescent lamp shows separate coloured images, and the LED shows a smooth rainbow. That difference is the whole project.

## 2. Know the camera
1. Take a photo of a ruler from exactly 300 mm. Read the width W that fits in the frame. Field of view = 2·atan(W / 600).
2. Copy the photo to the laptop and read the lens data:
   ```bash
   exiftool photo.jpg | grep -iE 'focal|f.?number|image size|iso|exposure'
   ```
3. Measure the phone and the lens position. Fill the table in [cad/notes.md](../cad/notes.md) section 1.
4. Find the manual controls: ISO, shutter, focus, white balance, RAW.

**Done when:** you have f₂, the f-number, image width in pixels, field of view, and lens position.

## 3. Choose the layout (important: read before cutting)
The v1 table in [how-it-works.md](how-it-works.md) has light hitting the grating straight on (θᵢ = 0) with the camera tilted. Without a collimator lens this has a hidden problem: **each colour comes into focus at a different distance**, so only part of the spectrum can be sharp.

For a point on the slit at distance L, the grating makes an image at

r′ = L · cos²θₘ / cos²θᵢ

Turn the grating instead: lay it **flat on the phone lens** and tilt the tube. Now θₘ ≈ 0 for every colour, and the focus hardly changes.

| Layout (DVD, L = 250 mm, 3 mm lens opening, focused on green) | Focus distance, 436 → 656 nm | Focus blur at 436 nm | Focus blur at 656 nm |
|---|---|---|---|
| A: θᵢ = 0, camera tilted 47.6° | 163 → 53 mm | 4.8 nm | 10 nm |
| **B: grating flat on the lens, tube tilted 47.6°** | 537 → 537 mm | 0.1 nm | 0.1 nm |

(Mentor's ray trace, 2026-12-26. Re-derive the formula yourself: this is **Check B**.)

Hint for Check B: send two rays from the slit to two points on the grating, a small distance apart. How much does θᵢ change between them? How much does θₘ change? Where do the outgoing rays seem to cross?

**Done when:** you derived r′, chose A or B, and wrote the choice in [decisions.md](decisions.md).

## 4. Predict (paper, no code)
Use d(sin θᵢ + sin θₘ) = mλ with your layout. For layout B, choose θᵢ so that 546.1 nm leaves at θₘ = 0.
1. Update the geometry table in how-it-works.md. The "normal incidence" line changes.
2. Q1: θₘ for 404.7, 435.8, 546.1 and 700 nm.
3. Q2: does the full spread fit inside your field of view?
4. Check A, for your layout: keep λ fixed, differentiate, and find how the slit's angular width w/L turns into Δλ. Which cosine is left now?
5. Q3 to Q7. Then set thresholds for success tests 1 to 5 in [plan.md](plan.md).

**Done when:** every prediction has a number and a unit. Don't edit them after first light.

## 5. Make the grating
1. Cut a 2 × 2 cm piece from near the **outer edge**. Draw an arrow on it along the tracks (the direction the edge runs).
2. **DVD:** push a blade into the edge and split it into two thin discs. If one still has metal on it, press packing tape on and pull it off.
   **CD:** scratch the label side, press packing tape on, and pull the metal off.
3. Touch only the edges. Clean dye off with a little alcohol or soapy water, then let it dry.

**Done when:** you can see through the piece, and a lamp seen through it has a rainbow to the side.

## 6. Make the slit
1. Cut a 5 × 15 mm window in black card.
2. Tape one blade along the window. Put a paper spacer against it, push the second blade up to the spacer, tape it, and pull the paper out.
3. Get the paper thickness from a stack: measure 100 sheets with a ruler and divide by 100. Start with 2 sheets.

**Done when:** held up to a lamp, the slit is an even bright line with no wedge shape and no light around it. Write down w ± its uncertainty.

## 7. Make the body (layout B)
Numbers for a DVD, a 40 × 40 mm square tube and L = 250 mm. Recalculate if you change anything.

```
side view

   slit
    ╲ ╲
     ╲ ╲   tube, 250 mm along the middle
      ╲ ╲
       ╲ ╲
     ───▒▒───  card plate with a hole, grating taped over the hole
     [ lens ]
     ═════════ phone, flat
```
1. Cut the lower end of the tube at a slant. The angle between the tube axis and the phone's back is 90° − 47.6° = 42.4°. One wall is 40 · tan 47.6° ≈ 44 mm longer than the wall opposite: 272 mm and 228 mm.
   (CD: the tube tilts only 20°, so the difference is about 15 mm: 257 mm and 243 mm.)
2. Line the inside with black. Halfway along, add a card with a 15 mm hole to stop stray reflections.
3. Fix the slit on the square end. The slit runs **across** the tilt direction, parallel to the edge where the slanted end meets the short wall.
4. Make a flat plate for the slanted end with a lens-sized hole. Tape the grating over it with the arrow (tracks) **parallel to the slit**.
5. Lean the tube out past the top edge of the phone, so the colours spread along the long side of the photo.
6. Hold the plate on the phone with rubber bands or tape on an old case. Seal the gaps with black tape.

**Done when:** in a bright room with the slit covered, a photo at your longest exposure is almost black.

## 8. First light
1. Put white paper in front of the lamp so the slit is evenly lit.
2. Set focus by hand. For layout B start near **0.5 m**, not 25 cm. Step through focus and keep the sharpest. Judge the sides of the line: its top and bottom ends focus at a different distance and stay soft.
3. If lines are slanted or fuzzy at every focus, rotate the grating a little.
4. Lock ISO (lowest), shutter, focus and white balance. Use 1/50 s or slower in steps of 1/100 s to avoid lamp flicker.
5. Keep the brightest pixel under 250 in every colour channel.

**Done when:** you see separate sharp lines, with violet-blue and green clearly apart. This is success test 1.

## 9. Take the data set (don't move anything between shots)
| Set | Shots | For |
|---|---|---|
| Dark: slit covered | 10 | Subtract, and get camera noise |
| Fluorescent lamp | 10 | Calibration |
| Daylight on white paper, longer exposure | 10 | More known lines, and the validation line |
| Fluorescent lamp again | 3 | Did anything move? |
| LED, phone screen, other lamps | 2 each | Things to measure |

Save in `media/raw/2026-MM-DD_name/` with a `settings.txt` (ISO, shutter, focus, w, L, room temperature). That folder is ignored by git, so back it up.

**Done when:** the first and last lamp photos have their lines on the same pixel, within your fit error.

## 10. Code (start any time: it needs no hardware)
The Python setup is done, and `code/sim/forward_model.py` already makes a fake mercury spectrum. Run it from the project folder:
```bash
uv run python code/sim/forward_model.py
```

**Next changes to `forward_model.py`**
1. Add the incidence angle θᵢ to `diffraction_angle_deg`. Now it assumes θᵢ = 0 (layout A). With layout B the camera tilt becomes about 0.
2. Replace the guess `FWHM_NM = 2.0` with your Check A result, calculated from w and L. Then add the pixel and grating limits.
3. Replace `FOCAL_MM`, `PIXEL_UM` and `N_PIXELS` with the numbers from step 2.
4. ~~Remove the two unused imports at the top.~~ Done 2026-12-30.

**Then write**

| Script | It must | Pass check |
|---|---|---|
| `forward_model.py` (S1) | The four changes above | Line positions match Q1 and Q3. Width matches Check A |
| `analysis.py` (S2) | Photo or fake spectrum → subtract dark → average a **narrow** band of rows (lines curve a little) → peaks → Gaussian fits → pixel centre ± error | On noise-free fake data it returns the true pixels |
| `calibrate.py` (S2) | Match centres to known lines, fit pixel → nm, print residuals | On fake data, a line left out of the fit comes back within its error bar |
| `montecarlo.py` (S3) | Repeat S1 + S2 many times with new noise | Scatter falls as 1/√(frames) |

The starter code for the Gaussian fit is in [source-guide.md](source-guide.md). Lines 577.0 and 579.1 overlap, so fit them together with two Gaussians. Dark lines in daylight are dips: divide by a smooth curve first, then fit 1 − spectrum.

**Done when:** all four pass on fake data. Only then use real photos.

## 11. Calibrate on real photos
| Source | Lines (nm, check each on NIST) | Notes |
|---|---|---|
| Fluorescent lamp (mercury) | 404.7, 435.8, 546.1, 577.0, 579.1 | 404.7 may be too faint. The lamp's coating adds other lines, one very close to 546 and one near 611: don't use them as mercury |
| Daylight (dark lines) | 486.1 (H), 517 (Mg group), 527.0 (Fe), 589.3 (Na pair), 656.3 (H) | Needs a narrow slit. Average many frames |
| Neon indicator | 585.2, 640.2, 703.2 | Many more lines nearby: match carefully |

- **Trap:** a quadratic has 3 unknowns. Fitted to 3 lines, it gives zero residuals and tells you nothing. Use at least 5 lines in the fit, plus 1 held out.
- RMS residual = √(sum of squares / (lines − unknowns)).
- Choose the held-out line **before** fitting. Good choice: 589.3 nm, in the middle of the range.

**Done when:** tests 2 and 3 in plan.md have a number, an uncertainty, and pass or fail.

## 12. Measure and compare
| # | Experiment | Change | Tests |
|---|---|---|---|
| 1 | Slit width | 1, 2, 3, 4 paper sheets | Check A, and H1 |
| 2 | Averaging | 1, 2, 5, 10 frames | H2 |
| 3 | Repeatability | Take the phone off and put it back, 10 times | Test 5 |
| 4 | Drift | One photo every 5 minutes for an hour | H4, Q10 |
| 5 | Layout A against B | Same slit, same L | Check B |
| 6 | CD against DVD | Swap the plate and the tube end | Dispersion |

Fill in the Measured column in how-it-works.md. Where a prediction is wrong, find out why: that is the best part of the write-up.

## 13. Write it up
- [ ] README: photo of the build, one calibrated spectrum, predicted against measured table
- [ ] What failed, with photos
- [ ] LOG.md after every session

## What can wait for the order
| Part | What it adds |
|---|---|
| Green 532 nm laser | Track pitch (test 6), and a second validation line |
| Achromatic lens | v2: brighter, and any layout stays in focus |
| 3D-printed body | Better repeatability. Build it after the cardboard one shows what must adjust |
| Calipers | Smaller uncertainty in w and L |
