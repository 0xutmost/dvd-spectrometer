# Decisions

| Date | Decision | Why | Alternatives |
|---|---|---|---|
| 2026-12-17 | Aim for the highest precision on a low budget; simulate first, then test each idea on hardware | Uses my CS + physics; cheap; every sim result becomes a testable prediction | Build first and tune by trial |
| 2026-12-20 | 3D-printed body (parametric CAD) instead of cardboard | Rigid, repeatable, adjustable mounts, portfolio CAD evidence | Cardboard on a rigid base (faster, no printer needed) |
| 2026-12-27 | Go directly to v3; test it module by module | No DVD at home, and I don't want to spend time on a finished v1 | v1 from home parts first, then v2, v3 |
| 2026-12-28 | Detector: my phone (Galaxy A05s), not a USB camera | I already have it, and 400-700 nm fits in one picture | USB camera first (more money, a second lens) |
| 2026-12-29 | v4: lens f = 150 instead of 100, and a 1.5 mm hole in front of the phone | A phone camera blurs. Longer lens = the slit looks thinner; small hole = only the sharp middle of the phone's lens is used. Lines get about 1.7 times thinner in the simulation | v3 as it is: about 5 times more light |
| 2026-12-30 | Build v5: photograph the second rainbow | Lines 2.4 times thinner with the same parts (0.22 instead of 0.52 nm), so the sodium pair splits | v4 only; Blu-ray disc (its grooves are too narrow for visible light in the second rainbow) |
| 2026-12-30 | **One body for all three setups (3-in-1)** instead of three instruments | v5 loses the red above 660 nm and v6 sees only 45 nm at once. With swappable detector holders I keep the full range and get the thin lines too | Three separate builds; only v5; only v6 |
| 2026-12-30 | DVD at 60° for all setups | The lamp, lens and DVD never move. The second rainbow fits up to 660 nm, and setup 1 loses almost nothing against 47.6° | 47.6° (v3, v4): best for the first rainbow only |
| 2026-12-30 | Lens: AliExpress achromat, 25.4 mm, f = 149.2, about $20-25 | In the simulation it is as good as a Thorlabs lens, because only 5 mm in the middle are used, and it costs less with shipping | Thorlabs LA1433-A ($37.71 + shipping); ball lens (useless here) |
| 2026-12-30 | Calibrate with mercury **and** neon, and fit the phone lens distortion too | With mercury alone the red end of setup 2 is up to 1.9 nm wrong; with both it is 0.001 nm (simulated) | Mercury only; quadratic fit |
| 2026-12-30 | After a knock, correct the phone's **angle** in the formula, not the pixels | 0.002 instead of 0.05 nm of error left in setup 2 (simulated) | Shift all pixels |
| 2026-12-30 | Blade cover raised, lamps at least 20 cm away | The clamp now covers both blades completely. A hot bulb close to the slit would soften the plastic | Lamp at 4 cm: more light, too hot |
| 2026-12-30 | Buy in steps, camera (setup 3) last | The second rainbow may be too faint. A cardboard test for about $8 answers that before I pay for the print | Order everything at once |

## Still open
- [ ] **Is the second rainbow bright enough?** (cardboard test, shopping list step 1)
- [ ] How do I set the 0.1 mm slit gap, and how do I check it?
- [ ] How do I hold the phone so it can't turn by 0.06°? Rubber bands are only the first idea
- [ ] My headline number, with a unit
- [ ] Predictions Q1-Q10 for the 3-in-1 in [how-it-works.md](how-it-works.md), **before** building
- [ ] Real sizes of phone, lens and camera board
