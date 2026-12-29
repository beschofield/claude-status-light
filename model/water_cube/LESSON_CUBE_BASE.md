# Onshape lesson: the water cube base (written 2026-12-06)

**Goal:** model the base in [`make_cube_base.py`](make_cube_base.py) in Onshape, feature for
feature, with the same variable names. Claude generated the STL; this lesson is the same model as
Onshape steps, so you can build it, change it, and learn from it. Pictures: [README](README.md).

**New tools in this lesson:** a **Variable Studio**-style list of derived variables (expressions
built from other variables), **Center point rectangle**, sketching on a face inside a pocket,
**Revolve**, a second part in the same Part Studio, **Extrude with a start offset**, Boolean
**scope** (cut only one part), and **Boolean Union**.

**Time:** about 1–1.5 hours.

---

## For a Claude session teaching or extending this

Keep this file and the generator in step: same names, same order. Use expressions, not typed
numbers ("label should read" is only a check). In top views, say "vertical distance from the X
axis line" and "horizontal distance from the Y axis line"; Onshape distances are positive, so
negative-side positions are typed as positive and the point is placed on the negative side.

**Orientation:** z = 0 is the table. The lamp's **back** (USB cable) is **−Y**: the **bottom of the
screen in the Top view**. The pocket floor is at z = `floor_t`.

---

## Step 0: new Part Studio and variables (~15 min)

In the "claude status light" document, click **+** (bottom left) → **Create Part Studio**, rename
the tab `water-cube-base`. Units mm.

Add each variable with the **Variable** feature (the `(x)` icon), in this order. Later ones use
earlier ones, so order matters. Type the expression exactly, with the `#`.

| Name | Expression | Label should read | What it is |
|---|---|---|---|
| `cube_w` | `77.1` | 77.1 | base outer width: fits the one-piece cube (76.8 × 77.05 printed); `76` for the glued panels |
| `tongue_in` | `2.2` | 2.2 | panel tongue's outer face, in from the outside |
| `tongue_t` | `1.88` | 1.88 | tongue thickness |
| `tab_l` | `5.1` | 5.1 | tab reach below the panel skin |
| `fit` | `0.4` | 0.4 | groove play per side |
| `base_h` | `18` | 18 | plinth height |
| `floor_t` | `2` | 2 | floor |
| `groove_d` | `#tab_l + 0.5` | 5.6 | groove depth |
| `groove_wall` | `2` | 2 | wall inside the groove |
| `cav_in` | `#tongue_in + #tongue_t + #fit + #groove_wall` | 6.48 | cavity starts this far in |
| `xiao_l` | `21` | 21 | XIAO length (measure yours) |
| `xiao_w` | `17.8` | 17.8 | XIAO width (measure) |
| `usb_over` | `0.5` | 0.5 | USB-C socket past the board edge (measure) |
| `pcb_t` | `1` | 1 | board thickness (measure) |
| `usb_c_h` | `3.2` | 3.2 | socket height on the board (measure) |
| `bridge_h` | `1.5` | 1.5 | air under the board |
| `bridge_w` | `2` | 2 | bridge width |
| `pad_clear` | `3` | 3 | bridges stop this far in from the long edges |
| `stop_h` | `3` | 3 | stop above the bridge |
| `usb_w` | `13.2` | 13.2 | cable plug opening width (owner's plug 12.23) |
| `usb_h` | `9.6` | 9.6 | cable plug opening height (owner's plug 8.56) |
| `usb_wall` | `2` | 2 | back wall at the port |
| `recess_w` | `#xiao_w + 2 * #fit + 4` | 22.6 | thinned strip of back wall |
| `recess_top` | `#base_h - #groove_d - 1` | 11.4 | top of the thinned strip |
| `xiao_y0` | `#cube_w / 2 - #usb_wall - #usb_over` | 36.05 | board's USB end, from the X axis line |
| `usb_zc` | `#floor_t + #bridge_h + #pcb_t + #usb_c_h / 2` | 6.1 | socket centre height |
| `ring_od` | `36.8` | 36.8 | ring outside |
| `ring_id` | `23.3` | 23.3 | ring hole |
| `ring_t` | `3.6` | 3.6 | ring thickness |
| `ring_rise` | `4` | 4 | ring top above the base top (low lights the cube evenly) |
| `seat_d` | `30` | 30 | seat disc |
| `seat_t` | `3` | 3 | seat thickness |
| `stem_d` | `14` | 14 | post stem |
| `spigot_t` | `1.6` | 1.6 | spigot wall |
| `spigot_h` | `2` | 2 | spigot height |
| `spig_od` | `#ring_id - 0.6` | 22.7 | spigot outside (0.3 play each side) |
| `wire_w` | `5` | 5 | wire groove width |
| `wire_dep` | `4` | 4 | wire groove depth into the stem |
| `ring_top` | `#base_h + #ring_rise` | 22 | |
| `seat_top` | `#ring_top - #ring_t` | 18.4 | |
| `cone_h` | `(#seat_d - #stem_d) / 2` | 8 | 45° cone |

> `fit` here is 0.4, unlike the mushroom base's `fit`. Variables belong to their own Part Studio,
> so the two don't clash.

---

## Step 1: the plinth (~5 min)

1. **Sketch** on the **Top** plane. **Center point rectangle** (in the rectangle dropdown): click
   the origin, then drag out a corner.
2. Dimension the width and height: `#cube_w` each. All black → ✓.
3. **Extrude** → New, depth `#base_h`. Rename the part `cube-base`.

## Step 2: the cavity (~5 min)

1. Sketch on the plinth's **top face**. Center point rectangle on the origin, both sides
   `#cube_w - 2 * #cav_in` (label 64.14).
2. **Extrude Remove**, depth `#base_h - #floor_t` (label 16), **Merge with all** ticked. The
   preview should go down into the block. If it points up into the air, click Opposite direction.

## Step 3: the groove (~10 min)

1. Sketch on the **top face** again (now a 6.48 mm square frame). Two center point rectangles on
   the origin:
   - outer: both sides `#cube_w - 2 * (#tongue_in - #fit)` (label 73.5)
   - inner: both sides `#cube_w - 2 * (#tongue_in + #tongue_t + #fit)` (label 68.14)
2. **Extrude Remove**: click inside the band between the two rectangles (only that region turns
   blue), depth `#groove_d`.
3. Check with a **section view** on the Front plane: a slot 2.68 wide, 5.6 deep, 1.8 mm in from
   the outside.

## Step 4: the thinned back wall and the USB opening (~15 min)

The back wall is 6.48 thick, too thick for a USB plug to seat. Thin it to 2 mm round the port.

1. Sketch on the **cavity floor** (the face at z = 2; you may need to rotate the view to click it).
   **Corner rectangle**, toward the bottom of the screen:
   - width `#recess_w`, centred on the Y axis line (add a **Midpoint**/**Symmetric** constraint
     with the Y axis line, or dimension each side edge `#recess_w / 2` from it)
   - outer edge: vertical distance from the X axis line `#cube_w / 2 - #usb_wall` (label 36.55)
   - inner edge: vertical distance from the X axis line `#cube_w / 2 - #cav_in - 1` (label 31.07):
     it runs 1 mm out into the open cavity so the cut has no paper-thin sliver
2. **Extrude Remove** *up*, depth `#recess_top - #floor_t` (label 9.4).
3. Sketch on the **outer back face** (the face toward −Y). Press **N** (normal to). Center point
   rectangle `#usb_w` wide × `#usb_h` tall; centre on the vertical line through the origin, at
   vertical distance `#usb_zc` above the bottom edge.
4. **Extrude Remove**, depth `#usb_wall + 1` (label 3), into the part. **Not Through all**: that
   would also cut the front wall.

## Step 5: bridges and stop for the XIAO (~10 min)

1. Sketch on the **cavity floor**. Three corner rectangles, each `2 * (#xiao_w / 2 - #pad_clear)`
   wide (label 11.8) and centred on the Y axis line. Their edges, as vertical distance from the
   X axis line (all on the −Y side):

   | Rectangle | Edge nearer the back | Edge nearer the centre |
   |---|---|---|
   | bridge 1 | `#xiao_y0` (36.05) | `#xiao_y0 - #bridge_w` (34.05) |
   | bridge 2 | `#xiao_y0 - #xiao_l + #bridge_w` (17.05) | `#xiao_y0 - #xiao_l` (15.05) |
   | stop | `#xiao_y0 - #xiao_l - #fit` (14.65) | `#xiao_y0 - #xiao_l - #fit - 2` (12.65) |

2. **Extrude** (Add): select both bridges, depth `#bridge_h`.
3. **Extrude** (Add): click **Show sketch** on the same sketch, select the stop, depth
   `#bridge_h + #stop_h` (label 4.5).

## Step 6: the post, with Revolve (~20 min, the new tool)

Revolve spins a half-profile around an axis. Draw the post's right half, then spin it.

1. Sketch on the **Front** plane. Press **N**.
2. **Construction line** (press **Q** to toggle construction mode, or use the dashed-line
   icon): a vertical line up from the origin. This is the axis.
3. **Line** tool, one closed outline, point by point in this order, starting on the axis at the floor (every point to the
   right of the axis; "r" is horizontal distance from the axis, "z" is height above the origin):

   | Point | r | z |
   |---|---|---|
   | A | 0 (on the axis) | `#floor_t` (2) |
   | B | `#stem_d / 2` (7) | `#floor_t` |
   | C | `#stem_d / 2` | `#seat_top - #seat_t - #cone_h` (7.4) |
   | D | `#seat_d / 2` (15) | `#seat_top - #seat_t` (15.4) |
   | E | `#seat_d / 2` | `#seat_top` (18.4) |
   | F | `#spig_od / 2` (11.35) | `#seat_top` |
   | G | `#spig_od / 2` | `#seat_top + #spigot_h` (20.4) |
   | H | `#spig_od / 2 - #spigot_t` (9.75) | `#seat_top + #spigot_h` |
   | I | `#spig_od / 2 - #spigot_t` | `#seat_top` |
   | J | 0 (on the axis) | `#seat_top` |

   Then close back to A along the axis. Use Horizontal/Vertical constraints on the straight
   runs, then dimension each point. C→D is the 45° cone: once C and D are dimensioned it is 45°
   by itself. All black → ✓.
4. **Revolve** (next to Extrude): pick the sketch region, **Revolve axis** = the construction line,
   **Full**, and choose **New** (not Add). This makes a second part, `post`. You'll cut the wire
   groove into the post alone in the next step, then join the two parts.

## Step 7: the wire groove, cut from the post only (~10 min)

1. Sketch on the **Top** plane. Corner rectangle, centred on the Y axis line, `#wire_w` wide, on
   the −Y side:
   - outer edge: vertical distance from the X axis line `#seat_d / 2 + 1` (16)
   - inner edge: vertical distance from the X axis line `#stem_d / 2 - #wire_dep` (3)
2. **Extrude Remove**:
   - tick **Start offset**, offset distance `#floor_t + 1` (3), upward: the groove stops 1 mm
     above the floor
   - depth `#ring_top - #floor_t` (20): past the spigot top
   - **Merge scope**: untick **Merge with all**, then click the **post** only. Otherwise the cut
     would also notch the XIAO's stop and bridge, which sit under it.
3. **Boolean** → **Union**, select `cube-base` and `post`. One part again.

## Step 8: check and export (~5 min)

- Right-click the part → **Mass properties**: volume should be **41,693 mm³** (within about 10 mm³:
  Onshape's circles are exact, the generator's have 96 sides).
- Section view on the Front plane, offset 4 mm: compare with
  [`out/preview_section.png`](out/preview_section.png).
- Right-click → **Export** → STL, mm. Print upright as in the [README](README.md).

## Change it later

- **Ring height**: `ring_rise`. Everything on the pedestal follows. Higher makes the bottom of
  the cube darker (the LEDs face up), so keep it low.
- **Groove too tight/loose** after the fit test: `fit`.
- **Your XIAO measures differently**: `usb_over`, `pcb_t`, `usb_c_h`, `xiao_l`, `xiao_w`. The USB
  opening and bridges follow.
- Change a number here, change the same name in `make_cube_base.py`, and rerun it, so the
  committed STL matches.
