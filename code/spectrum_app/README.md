# Spectrum app

`spectrum.html` turns phone photos from setups 1 and 2 of the [3-in-1 spectrometer](../../docs/spec-sheet.md) into a spectrum in nanometres. It is one file, needs no internet, and runs in the browser of the phone and the PC. Photos never leave the device.

**Tested only on simulated photos so far.** No real photo yet (2026-12-30). To try it now: open it, press "Load example".

## Use
1. **Photos:** choose the phone holder (setup 1 or 2). Load 3 dark photos (slit covered) and 3 to 10 photos of the light, all with the same settings. DNG from Open Camera is best.
2. **Calibrate:** load photos of a fluorescent lamp and of an orange neon light **together**. The app finds the mercury lines and says where the others lie; choose the neon lines 585.249 and 640.225 yourself. One line stays out of the formula as the honest test.
3. **Spectrum:** wavelengths with errors, line widths, comparison of up to 3 spectra, CSV and PNG.
4. **Experiments:** sharpness against slit width, Planck's constant from LEDs, absorbance against amount of dye.

After a small knock: load a new lamp photo and press "Correct the turn". After changing the holder, moving the DVD or a hard knock: calibrate again. For heights that can be compared: photograph a filament bulb and use "Make brightness fair".

## Files
| File | What |
|---|---|
| `spectrum.html` | The app. Script 1 (`id="core"`) is the maths, script 2 the screens |
| `make_test_photos.py` | Simulated DNG photos of both setups from `three_in_one.py`, saved in `media/raw/simulated/` (about 160 MB, not in git) |
| `test_core.mjs` | 27 tests with known answers |

```bash
uv run python code/spectrum_app/make_test_photos.py
node --test code/spectrum_app/test_core.mjs
```

## What it assumes
- Grating equation with 740 nm grooves and four unknowns: focal length of the phone, phone angle, angle of the light, distortion of the phone's lens. The distortion starts as "0 ± 2 %", so it needs a real reason to change.
- Errors are statistical (scatter and fit). They don't include a wrong bulb temperature or stray light.
- Setup 2: a third rainbow can add false mercury lines near 607.0 and 653.7 nm. The app names them.
- DNG files must be plain 16-bit. Packed ones give a message; open those with `rawpy`.
- Line values are typed in by hand: check them on the NIST Atomic Spectra Database before publishing.
- Setup 3 (USB camera) is not supported: one photo shows only about 45 nm, so it needs another calibration.
