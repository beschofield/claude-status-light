# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d>=2.5", "numpy", "trimesh", "matplotlib", "shapely", "networkx", "scipy", "rtree"]
# ///
"""Pictures of the finished lamp: the base plus the designer's panels folded into a cube.

Run:  uv run model/water_cube/make_preview.py [source]
      source: the one-piece 3MF (default ~/Claude/status-light-models/water-cube-onepiece, unzipped
      watercube1pc.3mf) or a folder of the five glued-version STLs (~/.../water-cube). Not in git.
      With the one-piece cube it also checks the fit: every tongue/tab point must land in the groove.
Out:  model/water_cube/out/preview_lamp.png     3D view, cube see-through, ring lit
      model/water_cube/out/preview_section.png  labelled side section through the middle (x = 0)

Panels are flat in the STLs (a cross-shaped net, back face on the bed at z = -5.36). Folding:
d = z + 5.36 is depth into the cube; each side's hinge edge is at 41.79 from the centre and its
skin is 70 mm long, so its skin bottom lands on the base top.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from matplotlib.patches import Rectangle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_cube_base as cb  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
PANELS = {"top": "水立方-顶面.stl", "s1": "水立方-侧面1.stl", "s2": "水立方-侧面2.stl",
          "s3": "水立方-侧面3.stl", "s4": "水立方-侧面4.stl"}
HINGE, BACK_Z = 41.79, -5.36
H = cb.cube_w / 2
H_GLUED = 38.0  # the glued panels fold to a 76 mm cube
SEC_X = 4.0   # section plane: just beside the pedestal's wire notch


def fold(name, v):
    H = H_GLUED
    x, y, z = v[:, 0], v[:, 1], v[:, 2]
    d = z - BACK_Z
    htop = cb.base_h + cb.skin_h
    if name == "top":
        return np.c_[x, y, htop - d]
    if name == "s1":
        return np.c_[-H + d, y, htop - (-HINGE - x)]
    if name == "s3":
        return np.c_[H - d, y, htop - (x - HINGE)]
    if name == "s2":
        return np.c_[x, -H + d, htop - (-HINGE - y)]
    return np.c_[x, H - d, htop - (y - HINGE)]


def load_onepiece(d):
    """The one-piece profile's 'Assembly': five panels placed by component transforms, printed top
    down (top panel at z = -37.55, open edge with the tabs at +37.55). Flipped onto the base."""
    import re
    top = (d / "3D/3dmodel.model").read_text()
    src = (d / "3D/Objects/object_13.model").read_text()
    out = {}
    for oid, t in re.findall(r'object_13.model" objectid="(\d+)"[^>]*transform="([^"]+)"', top):
        blk = src.split(f'<object id="{oid}"')[1].split("</object>")[0]
        v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', blk), float)
        f = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', blk), int)
        m = np.array(t.split(), float).reshape(4, 3)
        w = v @ m[:3] + m[3]
        w = np.c_[w[:, 0], -w[:, 1], (cb.base_h - cb.tab_l) + (37.55 - w[:, 2])]   # flip over (mirror y too)
        out[oid] = trimesh.Trimesh(w, f[:, ::-1], process=False)
    return out


def check_fit(panels):
    """Every cube vertex below the base top must sit inside the groove, above its floor."""
    v = np.vstack([m.vertices for m in panels.values()])
    low = v[v[:, 2] < cb.base_h - 0.01]
    inset = H - np.max(np.abs(low[:, :2]), axis=1)          # in from the base's outer face
    g0, g1 = cb.tongue_in - cb.fit, cb.tongue_in + cb.tongue_t + cb.fit
    floor = cb.base_h - cb.groove_d
    outer, inner, under = inset.min() - g0, g1 - inset.max(), low[:, 2].min() - floor
    print(f"fit: {len(low)} tongue/tab points; play to the groove's outer wall {outer:.2f} mm, "
          f"inner wall {inner:.2f} mm, floor {under:.2f} mm")
    over = (np.abs(v[:, :2]).max(axis=1) - H).max()
    print(f"cube's widest point vs the base's outer face: {over:+.2f} mm (negative = base sticks out)")
    assert outer > 0.1 and inner > 0.1 and under > 0.1, "the cube does not fit the groove"


def load_panels(pdir):
    out = {}
    for k, f in PANELS.items():
        m = trimesh.load(pdir / f, force="mesh")
        m.vertices = fold(k, np.asarray(m.vertices))
        out[k] = m
    return out


def ring_mesh():
    r = trimesh.creation.annulus(cb.ring_id / 2, cb.ring_od / 2, cb.ring_t, sections=64)
    r.apply_translation([0, 0, cb.ring_top - cb.ring_t / 2])
    return r


def xiao_mesh():
    b = trimesh.creation.box([cb.xiao_w, cb.xiao_l, cb.pcb_t + cb.usb_c_h])
    b.apply_translation([0, cb.xiao_y0 + cb.xiao_l / 2, cb.xiao_z0 + (cb.pcb_t + cb.usb_c_h) / 2])
    return b


def draw3d(base, panels):
    fig = plt.figure(figsize=(8, 9), dpi=150)
    ax = fig.add_subplot(111, projection="3d", computed_zorder=False)
    ax.set_facecolor("#1d1f24")
    fig.patch.set_facecolor("#1d1f24")

    def add(m, color, alpha, lw=0, step=1, z=1):
        f = m.vertices[m.faces[::step]]
        pc = Poly3DCollection(f, facecolor=color, alpha=alpha, linewidth=lw, edgecolor=color)
        pc.set_zorder(z)
        ax.add_collection3d(pc)

    # base, board and ring in ONE collection so matplotlib depth-sorts them together
    light = np.array([0.3, 0.5, 0.8]); light /= np.linalg.norm(light)
    parts = [(base, (0.86, 0.86, 0.88)), (xiao_mesh(), (0.18, 0.45, 0.31)), (ring_mesh(), (0.12, 0.12, 0.14))]
    faces, cols = [], []
    for m, rgb in parts:
        sh = np.clip(m.face_normals @ light, 0, 1) * 0.6 + 0.4
        faces.append(m.vertices[m.faces])
        cols.append(np.c_[np.outer(sh, rgb), np.ones_like(sh)])
    pc = Poly3DCollection(np.concatenate(faces), facecolor=np.concatenate(cols).clip(0, 1), linewidth=0)
    pc.set_zorder(1)
    ax.add_collection3d(pc)
    # 12 LEDs, the blue "working" comet, and a soft glow above the ring
    a = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    r = (cb.ring_id + cb.ring_od) / 4
    glow = np.r_[np.linspace(1, 0.25, 6), np.full(6, 0.12)]
    for s_, al in ((900, 0.05), (450, 0.07), (180, 0.10)):
        ax.scatter(r * np.cos(a), r * np.sin(a), np.full(12, cb.ring_top + 1), s=s_ * glow,
                   c=[(0.4, 0.65, 1.0, al)], depthshade=False, zorder=3)
    ax.scatter(r * np.cos(a), r * np.sin(a), np.full(12, cb.ring_top + 0.5), s=40 * glow + 6,
               c=[(0.7, 0.85, 1.0, max(g, 0.3)) for g in glow], depthshade=False, zorder=4)
    for k, m in panels.items():
        add(m, "#bfe3ff", 0.07, step=2, z=5)
    # cube edges so the outline reads
    t = cb.base_h + cb.skin_h
    for (x0, y0), (x1, y1) in [((-H, -H), (H, -H)), ((H, -H), (H, H)), ((H, H), (-H, H)), ((-H, H), (-H, -H))]:
        for zz in (cb.base_h, t):
            ax.plot([x0, x1], [y0, y1], [zz, zz], color="#cfe8ff", lw=0.8, alpha=0.7, zorder=6)
        ax.plot([x0, x0], [y0, y0], [cb.base_h, t], color="#cfe8ff", lw=0.8, alpha=0.7, zorder=6)
    ax.set_xlim(-50, 50); ax.set_ylim(-50, 50); ax.set_zlim(0, 100)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=20, azim=58)
    ax.set_axis_off()
    ax.set_title("Water cube status light: base, pedestal and ring (cube shown see-through)",
                 color="white", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "preview_lamp.png", facecolor=fig.get_facecolor())
    plt.close(fig)


def draw_section(base, panels):
    fig, ax = plt.subplots(figsize=(9, 9), dpi=150)
    plane_o, plane_n = [SEC_X, 0, 0], [1, 0, 0]

    def outline(m, color, lw, fill=None):
        s = m.section(plane_origin=plane_o, plane_normal=plane_n)
        if s is None:
            return
        p2, _ = s.to_2D(to_2D=np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, -SEC_X], [0, 0, 0, 1]]))
        if fill:
            for poly in p2.polygons_full:
                xs, ys = poly.exterior.xy
                ax.fill(xs, ys, color=fill, lw=0)
                for hole in poly.interiors:
                    hx, hy = hole.xy
                    ax.fill(hx, hy, color="white", lw=0)
        for e in p2.discrete:
            ax.plot(e[:, 0], e[:, 1], color=color, lw=lw)

    outline(base, "#333", 0.8, fill="#c9c9c9")
    for m in panels.values():
        outline(m, "#3a8fd0", 0.6)
    yx = cb.xiao_y0
    ax.add_patch(Rectangle((yx, cb.xiao_z0), cb.xiao_l, cb.pcb_t, color="#2f6f4f"))
    ax.add_patch(Rectangle((-H + cb.usb_wall, cb.xiao_z0 + cb.pcb_t), 7.5, cb.usb_c_h, color="#888"))
    for s in (-1, 1):
        ax.add_patch(Rectangle((s * cb.ring_od / 2 - (cb.ring_od - cb.ring_id) / 2 * (s > 0), cb.ring_top - cb.ring_t),
                               (cb.ring_od - cb.ring_id) / 2, cb.ring_t, color="#4a78c8"))
    ax.annotate("", xy=(0, cb.ring_top + 28), xytext=(0, cb.ring_top + 1),
                arrowprops=dict(arrowstyle="-|>", color="#4a78c8", lw=1.5))

    def lab(text, xy, xyt):
        ax.annotate(text, xy=xy, xytext=xyt, fontsize=8.5, color="#222",
                    arrowprops=dict(arrowstyle="-", color="#777", lw=0.6))

    t = cb.base_h + cb.skin_h
    lab("one-piece cube\n(water ripples inside)", (H - 1.5, 60), (48, 66))
    lab("top panel", (10, t - 2), (20, t + 6))
    lab("12-LED ring, facing up", (cb.ring_od / 2 - 3, cb.ring_top), (24, cb.ring_top + 22))
    lab("spigot centres the ring", (cb.ring_id / 2 - 1, cb.ring_top - 1), (6, cb.ring_top + 12))
    lab("pedestal: seat, 45° cone, stem\n(wire notch on the back side)", (-cb.stem_d / 2 + 1, cb.floor_t + 3), (-74, 40))
    lab("tongue + tab drop into\nthe groove (0.4 mm play)", (-H + 3.3, cb.base_h - 2), (-74, 27))
    lab("XIAO ESP32-C3 on bridges", (yx + 12, cb.xiao_z0 + 0.5), (-30, -9))
    lab("USB-C out the back", (-H, cb.usb_zc), (-74, 2))
    ax.text(0, -16, f"base {cb.cube_w:.0f} × {cb.cube_w:.0f} × {cb.base_h:.0f} mm  ·  ring top {cb.ring_rise:.0f} mm above the base  ·  "
            f"lamp about {t:.0f} mm tall", ha="center", fontsize=9)
    ax.set_aspect("equal")
    ax.set_xlim(-76, 76); ax.set_ylim(-20, t + 14)
    ax.set_title(f"Side section {SEC_X:.0f} mm off centre, beside the wire notch (back = left)", fontsize=11)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(OUT / "preview_section.png")
    plt.close(fig)


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Claude/status-light-models/water-cube-onepiece"
    OUT.mkdir(exist_ok=True)
    base = cb.to_trimesh(cb.build_base())
    if (src / "3D/3dmodel.model").exists():
        panels = load_onepiece(src)
        check_fit(panels)
    else:
        panels = load_panels(src)
    draw_section(base, panels)
    draw3d(base, panels)
    print("wrote", OUT / "preview_lamp.png", "and", OUT / "preview_section.png")


if __name__ == "__main__":
    main()
