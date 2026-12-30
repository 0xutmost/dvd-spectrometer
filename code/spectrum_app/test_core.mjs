// Checks the maths of spectrum.html on simulated DNG photos of both phone setups, where the true answers are known.
// Run:  uv run python code/spectrum_app/make_test_photos.py   (once)
//       node --test code/spectrum_app/test_core.mjs
import assert from "node:assert/strict";
import fs from "node:fs";
import test from "node:test";
import vm from "node:vm";

const here = new URL(".", import.meta.url), photos = new URL("../../media/raw/simulated/", here);
const code = fs.readFileSync(new URL("spectrum.html", here), "utf8").match(/<script id="core">([\s\S]*?)<\/script>/)[1];
const names = ["readDNG", "findBand", "photoToCurve", "average", "total", "findLines", "matchMercury", "calibrate", "waveOf", "waveError", "pixelOf", "nmPerPixel", "sensitivity", "widePeak", "absorbance", "straightLine", "MERCURY", "GREEN", "GHOSTS", "correctTurn"];
const app = vm.runInNewContext(`${code};({${names.join()}})`);
const close = (got, want, by, what = "") => assert.ok(Math.abs(got - want) <= by, `${what} got ${got}, expected ${want} ± ${by}`);
const NEON = [585.249, 640.225];

function instrument(setup) {
  const folder = new URL(`setup-${setup}/`, photos);
  let band;
  const load = kind => fs.readdirSync(folder).filter(f => f.startsWith(kind + "_")).map(f => {
    const b = fs.readFileSync(new URL(f, folder)), photo = app.readDNG(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
    band ??= app.findBand(photo, false);
    return app.photoToCurve(photo, false, band);
  });
  const lamp = load("lamp"), dark = load("dark"), neon = load("neon"), curve = kind => app.average(load(kind), dark);
  const match = app.matchMercury(app.findLines(app.average(lamp, dark)), 4096, setup);
  const fit = pairs => app.calibrate(Object.assign([...pairs], { start: match.pairs.start }), 2047.5, match.flip, setup), mercury = fit(match.pairs);
  // the same steps as in the app: lamp and neon photos together, then the two neon lines are chosen by hand
  const both = app.findLines(app.average([...lamp, ...neon], dark));
  const pairs = [...app.MERCURY, ...NEON].map(nm => ({ nm, ...both.map(l => ({ pixel: l.pixel, error: l.error, off: Math.abs(app.waveOf(mercury, l.pixel) - nm) })).sort((a, b) => a.off - b.off)[0] }));
  const cal = fit(pairs.filter(k => k.nm !== app.GREEN));
  const lines = (kind, options) => app.findLines(curve(kind), options).map(l => ({ ...l, wave: app.waveOf(cal, l.pixel), wide: l.width * app.nmPerPixel(cal, l.pixel) }));
  const near = (kind, nm, options) => lines(kind, options).sort((a, b) => Math.abs(a.wave - nm) - Math.abs(b.wave - nm))[0];
  return { match, fit, mercury, pairs, cal, curve, lines, near };
}

for (const setup of [1, 2]) {
  const it = instrument(setup), { cal, curve } = it, named = text => `setup ${setup}: ${text}`;

  test(named("all five mercury lines are recognised"), () => assert.deepEqual([...it.match.pairs.map(k => k.nm)].sort(), [...app.MERCURY]));
  test(named("the wrong setup does not fit the lamp"), () => {
    const wrong = app.matchMercury(app.findLines(curve("lamp")), 4096, 3 - setup);
    assert.ok(!wrong || wrong.quality < it.match.quality - 1, `right ${it.match.quality}, wrong ${wrong?.quality}`);
  });
  test(named("every hidden line comes back within 0.05 nm and 4 of its own errors"), () => {
    for (const hidden of it.pairs) {
      if (hidden.nm === 640.225) continue;                   // the end of the range: tested below
      const c = it.fit(it.pairs.filter(k => k !== hidden)), got = app.waveOf(c, hidden.pixel), error = app.waveError(c, hidden.pixel, hidden.error);
      close(got, hidden.nm, 0.05, hidden.nm); close(got, hidden.nm, 4 * error, hidden.nm);
    }
  });
  test(named("without neon the app says itself that the red end is uncertain"), () => {
    const red = it.pairs.find(k => k.nm === 640.225), error = app.waveError(it.mercury, red.pixel, red.error);
    close(app.waveOf(it.mercury, red.pixel), 640.225, 4 * error); assert.ok(error > 2 * app.waveError(cal, red.pixel, red.error));
  });
  test(named("pixel -> nm -> pixel gives the same pixel"), () => { for (const p of [700, 1700, 3300]) close(app.pixelOf(cal, app.waveOf(cal, p)), p, 1e-6); });
  test(named("dark lines of daylight"), () => {
    close(it.near("daylight", 486.13, { dips: true }).wave, 486.13, 0.05); close(it.near("daylight", 656.28, { dips: true }).wave, 656.28, 0.1);
  });
  test(named("neon lines that were not used come back"), () => { for (const nm of [614.306, 650.653]) close(it.near("neon", nm).wave, nm, 0.05); });
  test(named("a phone turned by 0.06 degrees is corrected with the green line"), () => {
    const moved = app.findLines(curve("lamp-moved")), strongest = moved.filter(l => Math.abs(app.waveOf(cal, l.pixel) - app.GREEN) < 3).sort((a, b) => b.stands - a.stands)[0];
    assert.ok(Math.abs(app.waveOf(cal, strongest.pixel) - app.GREEN) > 0.2, "the knock must be visible before the correction");
    const fixed = app.correctTurn(cal, strongest.pixel);
    close(Math.abs(fixed.turned) * 180 / Math.PI, 0.06, 0.005, "turn");
    for (const nm of [435.833, 579.066]) close(Math.min(...moved.map(l => Math.abs(app.waveOf(fixed, l.pixel) - nm))), 0, 0.03, nm);
  });
  test(named("LED colour is right after the brightness correction"), () => {
    const bulb = app.total(curve("bulb")), nms = bulb.map((_, p) => app.waveOf(cal, p)), s = app.sensitivity(bulb, cal, 2700);
    close(app.widePeak(nms, app.total(curve("led-red")).map((v, p) => s[p] > 0.04 ? v / s[p] : NaN)).wave, 630, 0.3);
  });
  test(named("absorbance of the dye"), () => {
    const clear = app.total(curve("bulb")), A = app.absorbance(app.total(curve("bulb-dye")), clear, 0.02 * Math.max(...clear));
    close(A[Math.round(app.pixelOf(cal, 520))], 0.6, 0.02);
  });
  if (setup === 2) test(named("the two sodium lines are seen apart"), () => {
    const found = it.lines("sodium").filter(l => Math.abs(l.wave - 589.3) < 1).sort((a, b) => a.wave - b.wave);
    assert.equal(found.length, 2); close(found[0].wave, 588.995, 0.03); close(found[1].wave, 589.592, 0.03);
  });
  test(named("the green line is as thin as the ray simulation says"), () => close(it.near("lamp", app.GREEN).wide, setup === 1 ? 0.52 : 0.23, setup === 1 ? 0.08 : 0.05));
}

test("ghosts of the third rainbow lie at 1.5 times the wavelength", () => { close(app.GHOSTS[0].nm, 606.984, 1e-3); close(app.GHOSTS[1].nm, 653.75, 1e-2); });
test("a calibration saved by the first version (3 numbers) still works", () => {
  const old = { flip: 1, middle: 2047.5, shift: 0, p: [3031, 0, 0.7385], cov: [] };
  close(app.waveOf(old, 2047.5), 740 * 0.7385, 1e-9); close(app.pixelOf(old, app.waveOf(old, 900)), 900, 1e-6); close(app.waveError(old, 900), 0, 1e-9);
});
test("straight line", () => { const f = app.straightLine([1, 2, 3, 4].map(x => ({ x, y: 2 + 3 * x }))); close(f.a, 2, 1e-9); close(f.b, 3, 1e-9); });
test("a file that is not a photo gives a clear message", () => assert.throws(() => app.readDNG(new TextEncoder().encode("hello world, not a photo").buffer), /not a DNG/));
