# Onshape lesson: the WLED Cube ring holder (written 2026-12-06)

**Goal:** model `make_ring_holder()` from [`make_wled_cube.py`](make_wled_cube.py) in Onshape,
feature for feature, with the same variable names. Pictures: [README](README.md).

**The base has no Onshape lesson.** It's the designer's mesh (an STL from their 3MF). Onshape
imports meshes, but it can't cut or join them like normal parts. The generator makes the cuts with
mesh booleans. To make the same cuts by hand, use Bambu Studio's negative parts:
[LESSON_BASE_BAMBU.md](LESSON_BASE_BAMBU.md).

**New tools in this lesson:** **Circular pattern** of features, and extruding **Up to** a height
measured from a sketch on a face.

**Time:** about 30-40 minutes.

---

## For a Claude session teaching or extending this

Keep this file and the generator in step: same names, same order. Use expressions, not typed
numbers ("label should read" is only a check). The holder prints flat side down: z = 0 is the
bed. In the Top view the first spoke points up the screen (+Y). The generator builds a spoke along
+X and rotates it to 90°, which gives the same result.

---

## Step 0: new Part Studio and variables (~10 min)

In the "claude status light" document, click **+** (bottom left) → **Create Part Studio** and
rename the tab `wled-ring-holder`. Units: mm.

Add each variable with the **Variable** feature (the `(x)` icon), in this order. Type each
expression exactly, including the `#`.

| Name | Expression | Label should read | What it is |
|---|---|---|---|
| `ring_od` | `36.8` | 36.8 | LED ring outside diameter |
| `ring_id` | `23.3` | 23.3 | LED ring hole |
| `seat_od` | `54.9` | 54.9 | holder diameter: the base's seat is 55.9 |
| `plate_t` | `3` | 3 | plate: fills the 3 mm seat flush |
| `hole_d` | `31` | 31 | hole into the pocket for the wires and resistor |
| `spoke_w` | `4` | 4 | spoke width |
| `lift` | `2` | 2 | ring sits this far above the plate |
| `spigot_gap` | `0.3` | 0.3 | tab clears the ring's hole by this (radius) |
| `spigot_h` | `1.2` | 1.2 | tab height above the ring's back |
| `r_in` | `#ring_id / 2` | 11.65 | ring hole radius |
| `sp_in` | `#r_in - #spigot_gap - 1` | 10.35 | tab's inner face: the tab is 1 mm thick |

---

## Step 1: the plate (~5 min)

1. **Sketch** on the **Top** plane. Draw a **Center point circle** at the origin and give it the
   diameter `#seat_od`. Draw a second one at the origin with the diameter `#hole_d`.
2. **Extrude** the ring-shaped region between them (click inside the band, not the middle): **New**,
   depth `#plate_t`.

Check: a flat washer, 54.9 across, 31 hole, 3 thick.

## Step 2: one spoke (~10 min)

The spoke bridges the hole so the post and tab have something to stand on.
1. **Sketch** on the **Top** plane. Draw a **Corner rectangle** above the origin, straddling the
   vertical (Y) axis.
2. Dimension it: width `#spoke_w`, with the Y axis through its middle (select the two side edges
   and the Y axis → **Symmetric** constraint). Bottom edge at vertical distance `#sp_in` from the
   X axis line. Top edge at `#hole_d / 2 + 0.5` from the X axis line, so it overlaps the plate by 0.5.
3. **Extrude**: **Add**, depth `#plate_t`, merge with the plate.

## Step 3: post and tab on the spoke (~10 min)

1. **Sketch** on the spoke's **top face**. Draw two rectangles, each `#spoke_w` wide and symmetric
   about the Y axis:
   - **post**: from `#r_in + 0.3` to `#r_in + 3.3` from the X axis line (it reads 11.95 to 14.95).
     The ring rests on this. The ring's pads sit further out, over the gap between spokes.
   - **tab**: from `#sp_in` to `#r_in - #spigot_gap` (10.35 to 11.35). This centres the ring by its hole.
2. **Extrude** the post region: **Add**, depth `#lift`.
3. **Extrude** the tab region from the same sketch: **Add**, depth `#lift + #spigot_h`.

Check: the tab stands 3.2 above the plate and the post 2. The ring's hole (radius 11.65) slips
over the tab with 0.3 to spare.

## Step 4: three of them (~5 min)

**Circular pattern** (the circle-of-dots icon): **Feature pattern**. Select the three features
from steps 2-3 in the Feature list. Axis: the **Z axis** (click the origin's Z, or the plate's hole
edge). Count `3`, full 360°.

Check against `out/ring_holder.stl`: Insert → Import the STL into a second Part Studio, or compare
by eye: three spokes at 90°, 210° and 330°, i.e. one at the top of the Top view and two at the
lower corners.

## Step 5: export

Right-click the part → **Export** → STL, mm. Print it flat side down with no supports.
