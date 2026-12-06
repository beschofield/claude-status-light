# Water cube lamp: base for the status light

A remix stand for MakerWorld model **1689905, "Water Cube LED Lamp (no hardware & no AMS)"**:
five textured panels that glue into a cube, with no base for the status light. **The user prints
the one-piece version** (a MakerWorld print profile, `watercube1pc.3mf`: the same panels combined
into one cube, printed top down). This base holds the XIAO
and lifts the 12-LED ring on a post inside the cube. Chosen 2026-12-06 (ring raised on a post).

![finished lamp](out/preview_lamp.png)
![side section](out/preview_section.png)

## Files

| File | What |
|---|---|
| `make_cube_base.py` | the generator: every size is a variable at the top (`uv run model/water_cube/make_cube_base.py`) |
| `out/cube_base.stl` | the base, 77.1 × 77.1 mm, 18 mm plinth, ring top 20 mm above it |
| `out/groove_test.stl` | the top 7 mm of the base only: fit test for the panels' tongue |
| `make_preview.py` | the two pictures above and the one-piece fit check; needs the designer's files (below) |
| [`LESSON_CUBE_BASE.md`](LESSON_CUBE_BASE.md) | the same model as Onshape steps |

The designer's files are **not in this repo** (Standard Digital File License: print for yourself,
don't share remixes). On charon: `~/Claude/status-light-models/water-cube/` (glued panels) and
`water-cube-onepiece/` (the one-piece 3MF, unzipped). The preview uses the one-piece cube and checks
its fit: 0.42 mm play to the groove's outer wall, 0.24 inner, 0.50 under the tabs.

## What was measured from the panels (2026-12-06)

- 76 mm square panels, mitred edges. The **flat back is the outside** of the cube; the water
  ripples (1.3–4.1 mm thick) face in.
- Each side panel's skin is 70 mm tall. Below it, a **tongue** 2.2–4.08 mm in from the outer face
  (1.88 thick) runs almost the full width for 2.1 mm, and a **6 mm tab** in the middle reaches
  5.1 mm below the skin. The base's groove takes both.
- Lamp height: 18 (base) + 70 = about 88 mm.
- **One-piece cube:** same panels, but its profile placed the sides 0.40 mm (X) and 0.53 mm (Y) too
  far out, so it prints 76.8 × 77.05 mm with the tongues that much further out (corner gaps 0–0.16
  mm, closed by the slicer). Hence `cube_w` = 77.1: the groove fits either way round, and the base
  is ~0.15 mm wider than the cube on two faces. Glued version: `cube_w` = 76.

## Choices made with defaults (change one number and rerun)

| Variable | Value | Why |
|---|---|---|
| `base_h` | 18 | the USB opening has to fit under the groove: 16.5 is the minimum, 18 leaves 1.5 mm spare |
| `ring_rise` | 20 | ring top above the base; the wire path from the XIAO to the ring is about 5 cm. Higher evens the light but needs longer wires (yours are ~6–10 cm) |
| `fit` | 0.4 | per side in the groove; the cube only rests in it |
| `seat_d` | 30 | smaller than the ring (36.8), so the solder pads and resistor on its back hang free |
| `usb_over`, `pcb_t`, `usb_c_h` | 0.5, 1.0, 3.2 | **nominal XIAO numbers: measure yours** and rerun before the final print |

## Print

- **Fit test first** (draft settings: 0.28 mm, 10–15% infill, 2 walls, default outer wall speed):
  `groove_test.stl`, flat side down. Set the printed cube on it: the tongues and tabs should drop
  in without force and not rattle much. Tight: raise `fit` to 0.5. Loose: 0.3.
- **Base:** 0.2 mm, upright (open top up), no supports. The USB opening's top is a 13 mm bridge and
  the cone is 45°, both fine. **White or light PLA** bounces the light back up into the cube; a
  dark base makes the bottom of the cube dimmer.
- **Cube:** the one-piece profile's settings (0.2 mm, 2 walls, 15% infill), in clear or translucent filament.

## Assemble

1. Plug the antenna into the XIAO's U.FL socket. Stick the flex antenna flat on a side wall inside
   the base, away from the USB cable.
2. Lay the XIAO on its bridges, USB-C end into the back opening, with the stop behind its far end.
   A dot of Blu-Tack or foam tape keeps it put.
3. Turn the ring so its pads (on the back) sit over the post's wire groove, press it onto the
   spigot (LEDs up), and tuck the three wires down the groove to the XIAO. A drop of hot glue or
   Blu-Tack holds the ring.
4. Plug in the USB-C cable, check the light (`claude-light --test`), then set the glued cube on
   top. It lifts straight off for access; don't glue it to the base.
