# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d>=2.5", "numpy", "trimesh"]
# ///
"""Checks for the WLED Cube base. Run after make_wled_cube.py:  uv run model/wled_cube/check_wled_cube.py

1. Fit: no overlap between the cut base and the XIAO, its socket, the owner's plug, a 4.5 mm cable,
   the seated ring holder, or the soldered wires (stubs off the edge pads, then straight up).
2. Lesson: LESSON_BASE_BAMBU.md's boxes, applied to the designer's mesh, give make_base()'s result.
Prints each overlap / difference in mm^3; anything over ~0.5 is a problem.
"""
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import make_wled_cube as w  # noqa: E402
from manifold3d import Manifold  # noqa: E402


def box(x0, x1, y0, y1, z0, z1):
    return w.box(x0, x1, y0, y1, z0, z1)


def cbox(size, centre):
    (sx, sy, sz), (cx, cy, cz) = size, centre
    return box(cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, cz - sz / 2, cz + sz / 2)


# LESSON_BASE_BAMBU.md, in base coordinates (World = base + (128, 128, 0)). Keep in step.
NEGATIVE = {
    "recess": ((18.6, 22.3, 7), (0, -9.75, 7.5)),
    "air_mid": ((18.6, 15.8, 2), (0, -9.5, 3.5)),
    "air_right": ((3.4, 22.3, 2), (7.6, -9.75, 3.5)),
    "air_left": ((3.4, 22.3, 2), (-7.6, -9.75, 3.5)),
    "air_back": ((18.6, 1.5, 2), (0, -20.15, 3.5)),
    "air_front": ((18.6, 1, 2), (0, 0.9, 3.5)),
    "wires_right": ((9.0, 12.9, 8.5), (10.4, -14.45, 6.75)),
    "wires_left": ((9.0, 12.9, 8.5), (-10.4, -14.45, 6.75)),
    "plug_channel": ((13.2, 26.1, 11.4), (0, -33.45, 5.7)),
    "cable_notch": ((7, 5, 8.75), (0, -48.5, 4.375)),
}
NORMAL = {"bridge_fill": ((11.8, 2, 1.5), (0, -0.6, 3.25))}


def main():
    with zipfile.ZipFile(w.SRC) as z:
        v, t = w.read_mesh(z, w.BASE_OBJ[0], w.BASE_OBJ[1])
    orig = w.to_manifold(v + [0, 0, w.BASE_OBJ[2]], t)
    base = w.make_base(v, t)

    bz = w.board_z
    top = bz + w.pcb_t
    pin = lambda k: w.y_usb + 2.88 + 2.54 * k        # pad centres along the edge, k = 0 at the USB-C end
    wire = 1.8                                        # insulation, a little generous
    parts = {
        "XIAO board": box(-w.xiao_w / 2, w.xiao_w / 2, w.y_usb, w.y_usb + w.xiao_l, bz, top),
        "USB-C socket": box(-4.5, 4.5, w.y_usb - w.usb_over, w.y_usb + 7, top, top + w.usb_c_h),
        "plug": box(-6.115, 6.115, w.y_usb - w.usb_over - w.plug_l, w.y_usb - w.usb_over,
                    w.usb_zc - 4.28, w.usb_zc + 4.28),
        "cable 4.4 mm": box(-2.2, 2.2, -51, w.y_usb - w.usb_over - w.plug_l, w.usb_zc - 2.2, w.usb_zc + 2.15),
        "ring holder": Manifold.cylinder(w.plate_t, w.seat_od / 2, w.seat_od / 2, 128).translate([0, 0, 26 - w.plate_t]),
    }
    # wires: 4 mm out from the edge at board level, then straight up past the pocket floor
    for name, side, k in (("VUSB wire", -1, 0), ("GND wire", -1, 1), ("D2 wire", 1, 2)):
        y = pin(k)
        x0, x1 = sorted((side * w.xiao_w / 2, side * (w.xiao_w / 2 + 4 + wire)))
        xs0, xs1 = sorted((side * (w.xiao_w / 2 + 4), side * (w.xiao_w / 2 + 4 + wire)))
        parts[name] = box(x0, x1, y - wire / 2, y + wire / 2, bz, top + wire) + \
            box(xs0, xs1, y - wire / 2, y + wire / 2, bz, 20)
    print("Fit (overlap with the base, mm^3):")
    for name, m in parts.items():
        print(f"  {name:14s} {(base ^ m).volume():8.3f}")

    lesson = orig
    for size, centre in NEGATIVE.values():
        lesson = lesson - cbox(size, centre)
    for size, centre in NORMAL.values():
        lesson = lesson + cbox(size, centre)
    print("Bambu lesson vs generator (mm^3):")
    print(f"  only in generator {(base - lesson).volume():8.3f}")
    print(f"  only in lesson    {(lesson - base).volume():8.3f}")


if __name__ == "__main__":
    main()
