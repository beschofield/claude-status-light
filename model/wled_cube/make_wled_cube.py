# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d>=2.5", "numpy", "trimesh"]
# ///
"""WLED Cube lamp adapted for the status light: XIAO ESP32-C3, the 12-LED ring 1643, the owner's USB-C cable.

Run:  uv run model/wled_cube/make_wled_cube.py [source.3mf]
      source defaults to ~/Claude/status-light-models/Lamp_Base(1).3mf
Out:  model/wled_cube/out/ring_holder.stl        new ring holder (ours, committed)
      model/wled_cube/out/base_status_light.stl  the designer's base with our cuts (NOT committed:
                                                  it is mostly the designer's mesh)
      model/wled_cube/out/wled_cube_status_light.3mf
                                                  the designer's project with both meshes swapped:
                                                  same plates, supports and settings (NOT committed)

The lamp is MakerWorld "WLED Cube - RGB-Würfellampe mit ESP32 D1 Mini" by Steven (CC BY-NC, a remix
of Rauks' "LED Ambient Lamp", CC BY). Personal prints only. Three parts, all white matte PLA:
  - diffuser: open-bottomed 100 x 100 x 109.2 mm box, 0.5 mm walls, printed top down. Unchanged.
  - base: 100 x 100 x 26 mm. A 100 mm square band, z 0-8.8, then a 49.3 mm half-width
    ledge the diffuser slides over, then a cone up to a 56 mm round seat (z 23-26) for the ring
    holder. Under the seat, a 31.3 x 40 mm electronics pocket, floor z = 10 (z = 8 in a middle strip).
    A 14.4 mm wide tunnel runs from the pocket's back edge (y = -20) out the back, open to the table;
    its ceiling drops from ~z 22 at the pocket to ~z 13.6 near the back wall.
  - ring holder: 54.9 mm disc for a ~50 mm ring. Replaced: ours is 36.8 / 23.3 mm.

Why the base needs cuts: the designer's D1 Mini sits on the pocket floor with its USB-C at ~z 13,
and the tunnel only fits a small plug. The owner's plug body is 12.23 x 8.56 x 25.5 mm (PR #14's
opening: 13.2 x 9.6). On the floor, its top would hit the tunnel ceiling near the back. So:
  1. a recess drops the XIAO 6 mm (board on bridges, socket centre z 6.6). Its USB-C half is
     widened to `wire_hw` either side: the ring's wires are soldered into the edge pads (VUSB and GND
     at the USB-C end, D2 third pin on the other side, ~8 mm in) and stick out past the 17.8 mm
     board (19.1 mm across the solder, owner 2026-12-06), then bend up to the ring. The far half
     stays board-width so it still centres the board. And
  2. the tunnel is cut to 13.2 wide x `chan_top` high for the plug's full length (still closed at the
     back wall: only the cable leaves through the designer's 14.4 x 8 opening), and
  3. a cable notch, `cable_w` wide, lifts that opening to just under the ledge the diffuser rests on
     (z 8.8), so the cable runs straight out under the diffuser's edge.

Layout (z = 0 on the table, -Y = back, where the cable leaves), base frame as the designer's.
"""
import io
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold

# --- the XIAO and the cable (same numbers as model/water_cube; measure and rerun) ---
xiao_l = 21.0
xiao_w = 17.8
pcb_t = 1.0
usb_c_h = 3.2         # socket height on top of the board
usb_over = 0.5        # socket sticks out past the board edge
plug_w = 13.2         # opening for the owner's plug body (12.23 x 8.56 x 25.5), as PR #14
plug_h = 9.6
plug_l = 25.5
fit = 0.4
wire_hw = 14.9        # widened half-width at the wired (USB-C) end: ~6 mm air per side; pocket is 15.65
wire_y = 12.0         # widened part runs this far along the board from its USB-C end (D2 wire ~8-9 mm)
cable_w = 7.0         # cable notch through the back wall (cables are ~3.5-5 mm)
ledge_z = 8.75        # the diffuser's bottom edge rests at z 8.8: the notch stays under it

# --- placement in the designer's base ---
y_usb = -20.0         # board's USB end, at the pocket's back edge (the tunnel starts here)
bridge_h = 1.5        # air under the board for the wire tails
pad_clear = 3.0       # bridges stop short of the castellated pads on the long edges
rec_floor = 2.5       # recess floor; board bottom at rec_floor + bridge_h = 4.0
board_z = rec_floor + bridge_h
usb_zc = board_z + pcb_t + usb_c_h / 2          # 6.6: socket centre
chan_top = usb_zc + plug_h / 2                  # 11.4
chan_back = y_usb - usb_over - plug_l - 0.5     # -46.5: 0.5 mm behind the plug body (skin above stays ~2 mm)

# --- ring holder (our ring: Adafruit 1643, 12 RGB, 36.8 / 23.3 mm, 3.6 mm with LEDs) ---
ring_od = 36.8
ring_id = 23.3
ring_t = 3.6
seat_od = 54.9        # designer's holder OD; the base's seat is 55.9 across, 3 mm deep
plate_t = 3.0         # fills the seat flush with the base top (z 26)
hole_d = 31.0         # opens into the pocket: wires and the resistor drop through it
spokes = 3
spoke_w = 4.0
lift = 2.0            # ring sits this far above the plate: room for the pads and wire tails
spigot_gap = 0.3      # spigot tabs clear the ring's hole by this much (radius)
spigot_h = 1.2        # spigot height above the ring's back

SRC = Path.home() / "Claude/status-light-models/Lamp_Base(1).3mf"
OUT = Path(__file__).parent / "out"
BASE_OBJ = ("3D/Objects/object_10.model", "5", 13.008867263793945)   # file, object id, lift to z=0
RING_OBJ = ("3D/Objects/object_3.model", "3", 2.898341178894043)


def read_mesh(z, name, oid):
    s = z.read(name).decode()
    m = re.search(rf'<object id="{oid}".*?<vertices>(.*?)</vertices>\s*<triangles>(.*?)</triangles>', s, re.S)
    v = np.array(re.findall(r'x="([^"]+)" y="([^"]+)" z="([^"]+)"', m.group(1)), float)
    t = np.array(re.findall(r'v1="(\d+)" v2="(\d+)" v3="(\d+)"', m.group(2)), int)
    return v, t


def to_manifold(v, t):
    from manifold3d import Mesh
    return Manifold(Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(t, np.uint32)))


def to_trimesh(m):
    mm = m.to_mesh()
    return trimesh.Trimesh(mm.vert_properties[:, :3], mm.tri_verts, process=True)


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def make_base(v, t):
    base = to_manifold(v + [0, 0, BASE_OBJ[2]], t)
    hw = xiao_w / 2 + fit
    # 1. XIAO recess: from the socket face to the board's far end, down to rec_floor
    recess = box(-hw, hw, y_usb - usb_over - fit, y_usb + xiao_l + fit, rec_floor, 11.0) + \
        box(-wire_hw, wire_hw, y_usb - usb_over - fit, y_usb + wire_y, rec_floor, 11.0)
    # 2. plug channel: plug width, up to chan_top, from the socket face back to chan_back
    chan = box(-plug_w / 2, plug_w / 2, chan_back, y_usb - usb_over + 0.01, -1.0, chan_top)
    notch = box(-cable_w / 2, cable_w / 2, -51.0, chan_back + 0.5, -1.0, ledge_z)
    base = base - recess - chan - notch
    # bridges under the board's two short ends, clear of the long edges' pads
    bx = xiao_w / 2 - pad_clear
    for y0 in (y_usb + 0.6, y_usb + xiao_l - 2.6):
        base = base + box(-bx, bx, y0, y0 + 2.0, rec_floor - 0.01, board_z)
    return base


def make_ring_holder():
    plate = Manifold.cylinder(plate_t, seat_od / 2, seat_od / 2, 128) - \
        Manifold.cylinder(plate_t + 2, hole_d / 2, hole_d / 2, 96).translate([0, 0, -1])
    r_in = ring_id / 2
    sp_in = r_in - spigot_gap - 1.0                # spigot tab: 1 mm thick, just inside the ring's hole
    part = plate
    for k in range(spokes):
        a = 90 + k * 360 / spokes                  # one spoke at the front (+Y), two at the back corners
        spoke = box(sp_in, hole_d / 2 + 0.5, -spoke_w / 2, spoke_w / 2, 0, plate_t)
        post = box(r_in + 0.3, r_in + 3.3, -spoke_w / 2, spoke_w / 2, plate_t - 0.01, plate_t + lift)
        spig = box(sp_in, r_in - spigot_gap, -spoke_w / 2, spoke_w / 2, plate_t - 0.01, plate_t + lift + spigot_h)
        part = part + (spoke + post + spig).rotate([0, 0, a])
    return part


def write_3mf(src, base_tm, ring_tm, dest):
    """Copy the designer's project, swapping the base and ring meshes.

    Each build item lifts its object by a fixed z (the original's half height), so each new mesh is
    centred in x/y and shifted to put its bottom at -lift: it lands on the bed, not under it."""
    def model_xml(tm, lift):
        c = (tm.bounds[0] + tm.bounds[1]) / 2
        c[2] = tm.bounds[0][2] + lift
        v = tm.vertices - c
        vs = "".join(f'<vertex x="{a:.5f}" y="{b:.5f}" z="{d:.5f}"/>' for a, b, d in v)
        ts = "".join(f'<triangle v1="{a}" v2="{b}" v3="{d}"/>' for a, b, d in tm.faces)
        return vs, ts, c

    with zipfile.ZipFile(src) as zi, zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as zo:
        for info in zi.infolist():
            data = zi.read(info.filename)
            for (name, oid, lift), tm in ((BASE_OBJ, base_tm), (RING_OBJ, ring_tm)):
                if info.filename == name:
                    s = data.decode()
                    vs, ts, _ = model_xml(tm, lift)
                    s = re.sub(rf'(<object id="{oid}".*?<vertices>).*?(</vertices>\s*<triangles>).*?(</triangles>)',
                               lambda m: m.group(1) + vs + m.group(2) + ts + m.group(3), s, count=1, flags=re.S)
                    data = s.encode()
            if info.filename == "Metadata/model_settings.config":
                s = data.decode()   # face counts the slicer shows; stale ones only trigger a recount
                s = s.replace('face_count="22618"', f'face_count="{len(base_tm.faces)}"')
                s = s.replace('face_count="3056"', f'face_count="{len(ring_tm.faces)}"')
                data = s.encode()
            # thumbnails stay the designer's; the slicer redraws them on the next slice
            zo.writestr(info, data)


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else SRC
    OUT.mkdir(exist_ok=True)
    with zipfile.ZipFile(src) as z:
        v, t = read_mesh(z, BASE_OBJ[0], BASE_OBJ[1])
    base = to_trimesh(make_base(v, t))
    ring = to_trimesh(make_ring_holder())
    assert base.is_watertight and ring.is_watertight
    base.export(OUT / "base_status_light.stl")
    ring.export(OUT / "ring_holder.stl")
    write_3mf(src, base, ring, OUT / "wled_cube_status_light.3mf")
    print(f"socket centre z {usb_zc:.1f}, channel top {chan_top:.1f}, channel back y {chan_back:.1f}")
    print(f"ring bottom z {26 - plate_t + plate_t + lift:.1f} (base top 26), LEDs' top z {26 + lift + ring_t:.1f}")
    print("base", base.bounds.round(2).tolist(), "vol", round(base.volume))
    print("ring holder", ring.bounds.round(2).tolist(), "vol", round(ring.volume))


if __name__ == "__main__":
    main()
