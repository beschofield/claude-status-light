# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d>=2.5", "numpy", "trimesh"]
# ///
"""Base for the water cube lamp: holds the XIAO and sets the ring on a short pedestal inside the cube.

Run:  uv run model/water_cube/make_cube_base.py
Out:  model/water_cube/out/cube_base.stl   the base (print upright, open top up, no supports)
      model/water_cube/out/groove_test.stl the top 7 mm only: a quick fit test for the panels' tongue

The cube is MakerWorld model 1689905 ("Water Cube LED Lamp"), five panels printed by the user from
the designer's STLs (not in this repo: ~/Claude/status-light-models/water-cube/). It has no base.
Measured from those STLs (2026-12-06):
  - panels are 76 mm square, mitred edges, flat back = the OUTSIDE of the cube, water ripples inside
  - each side panel's flat skin is 70 mm tall; below it, a tongue (2.2-4.08 mm in from the outer
    face, 1.88 thick) runs almost the full width for 2.1 mm, and a 6 mm wide tab in the middle
    reaches 5.1 mm below the skin
So the cube stands on the base's top face and the tongue + tabs drop into a square groove.

The user prints the ONE-PIECE version (2026-12-06): a MakerWorld print profile ("Combined the 4
sides and top into 1 piece", watercube1pc.3mf, in ~/Claude/status-light-models/water-cube-onepiece/).
Same five panel meshes, but its maker placed the sides 0.40 mm (X) and 0.53 mm (Y) too far out, so
the printed cube is 76.8 x 77.05 mm and the tongues sit that much further out (gaps at the corners
are 0-0.16 mm, which the slicer closes). With `cube_w` = 77.1 the groove takes the tongue either
way round with 0.25-0.55 mm play each side, and the base overhangs the cube's X faces by ~0.15 mm.
For the glued five-panel version set `cube_w` = 76.

Layout (z = 0 on the table, -Y = back, where the USB cable leaves):
  - plinth `cube_w` square, `base_h` tall, open at the top, floor `floor_t`
  - groove round the top, `tongue_in`..`tongue_in + tongue_t` from the outer face, plus `fit` each
    side, `groove_d` deep
  - XIAO lying flat at the back, USB-C end against the back wall, on two bridges under its short
    ends (kept clear of the castellated pads on the long edges), with a stop behind its far end
  - back wall thinned to `usb_wall` round the port so the plug seats; `usb_w` x `usb_h` opening
  - pedestal post in the centre: stem, 45-degree cone, seat disc, and a spigot that centres the
    ring by its 23.3 mm hole; ring top `ring_rise` above the base top
  - wire notch down the back of the pedestal (facing the XIAO), through the seat's edge; the
    ring's pads face the back so the three wires drop straight to the XIAO (~2.5 cm)
"""
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold

# --- the cube (measured from the designer's STLs) ---
cube_w = 77.1        # one-piece cube (76.8 x 77.05 printed); 76 for the glued panels
skin_h = 70.0        # side panel's flat skin, top edge to bottom edge (for the preview)
tongue_in = 2.2      # tongue's outer face, in from the cube's outer face
tongue_t = 1.88      # tongue thickness
tab_l = 5.1          # tab reaches this far below the skin's bottom edge

# --- printer / fit ---
fit = 0.4            # per side in the groove: loose, gravity holds the cube (slip fit was 0.5)

# --- base ---
base_h = 18.0        # plinth height; the cube stands on its top face
floor_t = 2.0
groove_d = tab_l + 0.5               # 5.6: air under the tab tips
groove_wall = 2.0                    # wall inside the groove
cav_in = tongue_in + tongue_t + fit + groove_wall   # 6.48: inner cavity starts this far in

# --- XIAO ESP32-C3 (nominal: measure yours, see docs/hardware.md) ---
xiao_l = 21.0
xiao_w = 17.8
usb_over = 0.5       # how far the USB-C socket sticks out past the board edge (measure)
bridge_h = 1.5       # air under the board for solder tails
bridge_w = 2.0
pad_clear = 3.0      # bridges stop this far in from the long edges (castellated pads)
stop_h = 3.0         # stop behind the far end, above the bridge
usb_w = 13.2         # opening for the cable's plug body: owner's cable 12.23 x 8.56 (2026-12-06),
usb_h = 9.6          # ~0.5 play each side; its bottom (z 1.3) is 0.7 below the cavity floor, fine
usb_wall = 2.0       # back wall round the port: thin, so the plug seats
pcb_t = 1.0
usb_c_h = 3.2        # socket height on top of the board
recess_w = xiao_w + 2 * fit + 4.0    # thinned strip of back wall
recess_top = base_h - groove_d - 1.0  # stays 1 mm under the groove

# --- ring and post ---
ring_od = 36.8
ring_id = 23.3
ring_t = 3.6
ring_rise = 4.0      # ring top above the base top. Was 20 (a raised post); lowered 2026-12-06 (user):
                     # the LEDs face up and light nothing below their own level, so a 20 mm post
                     # left the bottom ~20 mm of the cube unlit and the top corners at 0.28 of the
                     # top centre. At 4 mm: sides lit almost to the base, corners 0.42 (direct light).
seat_d = 30.0        # seat disc: the ring overhangs it, so the back pads are clear
seat_t = 3.0
stem_d = 14.0
spigot_t = 1.6       # spigot wall
spigot_h = 2.0       # under the ring's 3.6 thickness
spig_od = ring_id - 2 * 0.3          # 22.7: 0.3 play each side in the ring's hole
wire_w = 5.0         # wire groove width
wire_dep = 4.0       # depth into the stem

# derived heights
ring_top = base_h + ring_rise
seat_top = ring_top - ring_t
cone_h = (seat_d - stem_d) / 2       # 45 degrees: prints without support
xiao_y0 = -cube_w / 2 + usb_wall + usb_over   # board's USB end
xiao_z0 = floor_t + bridge_h                  # board's underside
usb_zc = xiao_z0 + pcb_t + usb_c_h / 2        # socket centre height


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl(h, d, x=0.0, y=0.0, z=0.0, d2=None, seg=96):
    return Manifold.cylinder(h, d / 2, (d2 if d2 is not None else d) / 2, seg).translate([x, y, z])


def square_ring(inset0, inset1, z0, z1):
    """Square band between inset0 and inset1 from the outer face."""
    h = cube_w / 2
    return box(-h + inset0, h - inset0, -h + inset0, h - inset0, z0, z1) - \
        box(-h + inset1, h - inset1, -h + inset1, h - inset1, z0 - 1, z1 + 1)


def build_base():
    h = cube_w / 2
    body = box(-h, h, -h, h, 0, base_h)
    body -= box(-h + cav_in, h - cav_in, -h + cav_in, h - cav_in, floor_t, base_h + 1)
    # groove for the tongue and tabs
    body -= square_ring(tongue_in - fit, tongue_in + tongue_t + fit, base_h - groove_d, base_h + 1)
    # thin the back wall round the USB port, then cut the opening
    body -= box(-recess_w / 2, recess_w / 2, -h + usb_wall, -h + cav_in + 0.01, floor_t, recess_top)
    body -= box(-usb_w / 2, usb_w / 2, -h - 1, -h + usb_wall + 1, usb_zc - usb_h / 2, usb_zc + usb_h / 2)

    # XIAO bridges under the short ends, and a stop behind the far end
    bx = xiao_w / 2 - pad_clear
    y_far = xiao_y0 + xiao_l
    body += box(-bx, bx, xiao_y0, xiao_y0 + bridge_w, floor_t - 0.01, xiao_z0)
    body += box(-bx, bx, y_far - bridge_w, y_far, floor_t - 0.01, xiao_z0)
    body += box(-bx, bx, y_far + fit, y_far + fit + 2.0, floor_t - 0.01, xiao_z0 + stop_h)

    # post: stem, cone, seat, spigot
    cone_z0 = seat_top - seat_t - cone_h
    post = cyl(cone_z0 - floor_t + 0.01, stem_d, z=floor_t - 0.01)
    post += cyl(cone_h, stem_d, z=cone_z0, d2=seat_d)
    post += cyl(seat_t, seat_d, z=seat_top - seat_t)
    post += cyl(spigot_h, spig_od, z=seat_top - 0.01) - cyl(spigot_h + 1, spig_od - 2 * spigot_t, z=seat_top)
    # wire groove down the back (toward the XIAO), through the seat edge. Cut from the post only,
    # before it joins the base, so the XIAO's stop and bridge stay whole.
    post -= box(-wire_w / 2, wire_w / 2, -seat_d / 2 - 1, -stem_d / 2 + wire_dep, floor_t + 1.0, ring_top + 1)
    body += post
    return body


def to_trimesh(man):
    mm = man.to_mesh()
    m = trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts))
    m.merge_vertices()
    return m


def main():
    out = Path(__file__).resolve().parent / "out"
    out.mkdir(exist_ok=True)
    base = build_base()
    m = to_trimesh(base)
    m.export(out / "cube_base.stl")
    test = base ^ box(-cube_w, cube_w, -cube_w, cube_w, base_h - 7.0, base_h + 1)
    t = to_trimesh(test.translate([0, 0, -(base_h - 7.0)]))
    t.export(out / "groove_test.stl")
    # clearances worth printing
    gap_post_xiao = (-stem_d / 2) - (xiao_y0 + xiao_l + fit + 2.0)
    gap_seat_wall = (cube_w / 2 - tongue_in - tongue_t) - seat_d / 2
    print(f"cube_base.stl: {m.extents[0]:.1f} x {m.extents[1]:.1f} x {m.extents[2]:.1f} mm, "
          f"{m.volume / 1000:.1f} cm3, watertight {m.is_watertight}")
    print(f"groove_test.stl: 7 mm slice, watertight {t.is_watertight}")
    print(f"groove {tongue_in - fit:.2f}..{tongue_in + tongue_t + fit:.2f} mm in from the outside, "
          f"{groove_d:.1f} deep; cavity wall {cav_in:.2f}")
    print(f"USB socket centre z {usb_zc:.1f}, opening z {usb_zc - usb_h / 2:.2f}..{usb_zc + usb_h / 2:.2f}, "
          f"recess top {recess_top:.1f}, groove floor {base_h - groove_d:.1f}")
    print(f"ring top z {ring_top:.1f} (cube inside top ~{base_h + skin_h - 4.1:.0f}); "
          f"XIAO stop to stem gap {gap_post_xiao:.1f} mm; ring edge to tongue {gap_seat_wall + (seat_d - ring_od) / 2:.1f} mm")
    assert gap_post_xiao > 0.5, "post hits the XIAO stop"
    assert usb_zc + usb_h / 2 < recess_top, "USB opening runs into the groove"


if __name__ == "__main__":
    main()
