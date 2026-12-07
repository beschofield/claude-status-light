# Bambu Studio lesson: the WLED Cube base cuts (written 2026-12-06)

**Goal:** make the same base as `make_base()` in [`make_wled_cube.py`](make_wled_cube.py), by
hand in Bambu Studio, starting from the designer's untouched project. The base is the designer's
mesh, so Onshape can't cut it. Bambu Studio can: a **negative part** is a shape the slicer cuts out
of the object, and a **normal part** added to an object is joined to it. Pictures:
[README](README.md).

**New tools in this lesson:** **Add negative part**, **Add part**, the part **Size** and
**Position** fields in **World coordinates**, and checking cuts in the sliced **Preview** with the
layer slider.

**Time:** about 30-45 minutes.

**Checked:** `uv run model/wled_cube/check_wled_cube.py` applies the eleven boxes below to the
designer's mesh and compares the result with the generator's base. They match to within 0.2 mm³;
the difference is a 0.01 mm overlap the generator adds at a joint. It also checks that the XIAO,
its wires, the plug and the cable all clear the base.

---

## For a Claude session teaching or extending this

Keep the box table in step with the generator and with `NEGATIVE`/`NORMAL` in
`check_wled_cube.py`: same names, same numbers. If you change a generator variable, recompute the
boxes, update both, and rerun the check: both differences should be ~0.
The cut is split into boxes that never overlap the bridges. That way it doesn't matter whether
Bambu Studio cuts negative parts out of added normal parts too.

---

## How the numbers work

All positions are **World coordinates** and give each box's **centre**. The designer placed the
base at X 128, Y 128 on the plate, so a point at (x, y) in the generator is at (128 + x, 128 + y)
in Bambu Studio. z is the height above the plate in both. The generator's **−Y (the back, where
the cable leaves)** is the **front edge of the plate**, nearest you in the default view.

## Step 0: open the designer's project (~5 min)

1. **File → Open project** → `~/Claude/status-light-models/Lamp_Base(1).3mf` (the designer's
   original, not ours). Pick your printer if asked, and keep the project's settings.
2. Click **plate 1 (Base)**. In the **Objects** list on the left, click the base. It's called
   `root`, and it already has a modifier, `Generisch-Würfel`: leave that alone.
3. Under the list, set the dropdown to **World coordinates**. **Position** should read
   **X 128, Y 128, Z 13.01**. If X or Y differs, add the difference to every X/Y below. Don't move
   the base from here on.

## Step 1: add one box and set it (~5 min, then ~2 min per box)

Do this once slowly, then repeat it for each row of the table.
1. Right-click `root` in the Objects list → **Add negative part** → **Box**. A grey box appears
   inside the base and a new line appears under `root`.
2. Right-click the new line → **Rename** and give it the box's name from the table. With eleven
   boxes, names save you later.
3. With that line selected, in the panel under the list (still **World coordinates**):
   - Click the **lock** icon next to Size/Scale so it shows unlocked: otherwise the three sizes
     change together.
   - Type the three **Size** values, pressing Tab after each.
   - Type the three **Position** values.
4. Check from the side (the view cube, or keys 1-6) that the box sits where the table says.

## Step 2: the cuts (negative parts)

| # | Name | Size X | Size Y | Size Z | Pos X | Pos Y | Pos Z | What it is |
|---|---|---|---|---|---|---|---|---|
| 1 | `recess` | 18.6 | 22.3 | 7 | 128 | 118.25 | 7.5 | the XIAO's slot, from the board's bottom (z 4) up into the pocket |
| 2 | `air_mid` | 18.6 | 15.8 | 2 | 128 | 118.5 | 3.5 | air under the board between the bridges |
| 3 | `air_right` | 3.4 | 22.3 | 2 | 135.6 | 118.25 | 3.5 | air under the right long edge (castellated pads) |
| 4 | `air_left` | 3.4 | 22.3 | 2 | 120.4 | 118.25 | 3.5 | air under the left long edge |
| 5 | `air_back` | 18.6 | 1.5 | 2 | 128 | 107.85 | 3.5 | air behind the back bridge, under the USB-C end |
| 6 | `air_front` | 18.6 | 1 | 2 | 128 | 128.9 | 3.5 | air in front of the front bridge |
| 7 | `plug_channel` | 13.2 | 26.1 | 11.4 | 128 | 94.55 | 5.7 | your plug: 13.2 x 9.6 opening, z 0-11.4, as long as the plug |
| 8 | `cable_notch` | 7 | 5 | 8.75 | 128 | 79.5 | 4.375 | the cable's way out, under the diffuser's edge (z 8.8) |
| 9 | `wires_right` | 9 | 12.9 | 8.5 | 138.4 | 113.55 | 6.75 | room for the D2 wire: the slot's USB-C half, widened |
| 10 | `wires_left` | 9 | 12.9 | 8.5 | 117.6 | 113.55 | 6.75 | room for the VUSB and GND wires |

Boxes 9 and 10 widen the USB-C half of the slot to 29.8 mm, about 6 mm of air either side of the
board, because the wires are soldered into the edge pads and bend up from there. They stop 12 mm
from the USB-C end, so the far half of the slot is still board-width and centres the board. They
start at x 5.9 so they never touch the bridges.

Boxes 2-6 run from z 2.5 to 4.5 and leave two **bridges** (z 2.5-4) under the board's short ends.
That's the generator's `bridge_h` = 1.5 of air for the wire tails. They overlap box 1 by 0.5 mm
so there's no skin left between them.

## Step 3: the fill box (a normal part)

The base has a round hole up through its middle (the designer's). The front bridge crosses it, so
without this box the bridge would have a gap in the middle.

Right-click `root` → **Add part** → **Box** (not "negative"), then set it as in Step 1:

| # | Name | Size X | Size Y | Size Z | Pos X | Pos Y | Pos Z | What it is |
|---|---|---|---|---|---|---|---|---|
| 11 | `bridge_fill` | 11.8 | 2 | 1.5 | 128 | 127.4 | 3.25 | front bridge, across the centre hole (prints as a short bridge) |

It touches the boxes beside it but doesn't overlap them, so no cut removes it.

## Step 4: check in the preview (~10 min)

1. **Slice plate**, then open the **Preview** tab. Drag the right-hand **layer slider** down:
   - **z 3.0-3.9**: two bars across the slot, at its back and front ends (the bridges), with air
     all round them. The front bar is whole, across the centre hole.
   - **z 4.1-6**: the slot, open at the back into the tunnel. Its back half (the USB-C end) is wide,
     29.8 mm, and its front half is board-width, 18.6 mm.
   - **z 9-11**: the slot opens into the designer's pocket. Behind it the plug channel runs back
     to 3.5 mm from the back face, where the cable notch takes over.
   - **z 0-8.8**: the cable notch in the middle of the back face, inside the designer's wider opening.
2. Supports: the project already has them on. The tunnel and the notch get support underneath,
   but the slot shouldn't need any.

If a box landed somewhere odd, it's usually the lock: unlocked Size, then retype all three values.

## Step 5: the ring holder

1. Click **plate 3 (Ring)**. Right-click the designer's ring holder → **Delete**.
2. **File → Import → Import 3MF/STL...** → `model/wled_cube/out/ring_holder.stl`. If it lands on
   another plate, drag it to plate 3. Flat side down, no supports.

## Step 6: save

**File → Save project as** → `wled_cube_by_hand.3mf`. It should slice the same as our
`out/wled_cube_status_light.3mf`. If you want, print either one.
