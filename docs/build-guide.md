# Building guide: 3-in-1 (setups 1 and 2)

**Not tried yet.** I will correct it while I build. Parts: [bom/README.md](../bom/README.md). Sizes: [spec-sheet.md](spec-sheet.md). Someone qualified should check the design before use.

## Before printing
1. **Cardboard test:** is the second rainbow visible? ([shopping list](../bom/README.md), step 1)
2. **Measure** the phone (without a case) and the real lens, put the sizes into the model, export new plates.
3. Print in black PETG on a 256 × 256 mm bed. Only the DVD holder needs supports. Leave the camera parts for later.

## DVD piece
Wear safety glasses and cut-resistant gloves: bits can fly off, and the edges are sharp.
1. On the side the laser reads, draw a line from the middle hole to the rim. Draw a box on it: 26 mm along the line, 32 mm across it, 3 mm in from the rim. Put a dot in a corner on the rim side.
2. Cut a quarter out of the disc with strong scissors, with the box in its middle.
3. Push an old plastic card between the two layers and pull them apart. No knife. Keep the clear layer with your box.
4. Cut out the box. Put on nitrile gloves, open a window, keep flames and the hot iron away, and dab the dye off with alcohol. Don't rub. Hold it only by the edges.

## Body
| # | Step | Look out for |
|---|---|---|
| 1 | Paint all inner walls matte black | No paint in holes, the lens seat, the DVD bed or the cones |
| 2 | Melt in 18 inserts at about 240 °C, slowly and straight: 9 in the base, 4 in the slit holder, 2 in the lens holder, 2 in the DVD holder, 1 in the leg tab of phone holder 2 | The iron burns: hold inserts with tweezers |
| 3 | Glue a screw into each knob with epoxy: M3 × 12 in four, M3 × 20 in the one for the leg. Wait one night | No glue on the threads |
| 4 | Lay two blades side by side over the slit window, bare edges together. Clamp with four M3 × 8 | Tape the edges you don't use. Tweezers and gloves |
| 5 | Set the gap to 0.1 mm, the same at both ends. Printer paper is about 0.1 mm thick | Check with a phone photo, never with your eye close to the blades |
| 6 | Lens on its ledge, **flatter side towards the slit**. Ring on top, two M3 × 8 | Stop as soon as the lens doesn't move. Never leave it in sunlight |
| 7 | Slit holder on the base: two M3 × 10. Lens holder between the rails: two knobs, still loose | The blades face outwards |
| 8 | DVD holder: three M3 × 10, tight | If this part moves, every line moves |
| 9 | DVD piece into its bed from the lens side, dot towards the detectors. Clip on, two M3 × 8 | The 32 mm side upright within 1°. Lying flat, not bent |
| 10 | Press a small-hole plate into each phone holder | It must not slide |
| 11 | Black felt under the slanted edge of the lid | Close light gaps with black tape |

## First light
1. Put holder 1 on the two cones and tighten the knobs. It must not rock.
2. Phone in: camera edge down, pushed against the wall and the end stop, held with rubber bands.
3. Fluorescent desk lamp, at least 20 cm from the slit. Lock focus on "far", exposure, ISO and white balance. Use the 2-second timer.
4. Room dark, lid off: slide the lens holder until the green line is thinnest. Tighten its knobs.
5. If the rainbow slants, turn the DVD piece a little in its bed.
6. Lid on. Take 3 dark photos (slit covered), 3 of the lamp, 3 of an orange neon light. Load them in [the app](../code/spectrum_app/README.md) and calibrate.
7. **Pass:** the test line that was left out is right within 0.2 nm.

## Changing to setup 2
Lid off, phone out, two knobs off. Lift holder 1 straight up, lower holder 2 onto the same cones, tighten. Turn the knob on its leg until the screw just touches the table. Phone in, now with the camera edge **up**. **Calibrate again after every change.**

## Other lights
- Sun, lasers, germicidal UV lamps: never.
- Gas tubes (hydrogen) run on thousands of volts: only a school's enclosed one, with a teacher.
- Salt flames: only in a school lab with a teacher, at least 40 cm away. No liquid fuel.
- Neon: photograph the orange light of a power strip from outside. Never open it.
- Coloured liquids: use a battery or USB lamp.
