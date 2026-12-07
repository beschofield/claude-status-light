# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d>=2.5", "numpy", "trimesh", "scipy", "networkx", "shapely", "rtree", "matplotlib"]
# ///
"""Side sections of the adapted WLED Cube base, ring holder, XIAO and the owner's plug.

Run (after make_wled_cube.py):  uv run model/wled_cube/make_preview.py  (from the repo root)
Out:  model/wled_cube/out/preview_section.png
"""
from pathlib import Path

import matplotlib
import trimesh

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import sys  # noqa: E402
sys.path.insert(0, str(Path(__file__).parent))
import make_wled_cube as w  # noqa: E402

OUT = Path(__file__).parent / "out"


def boxm(x0, x1, y0, y1, z0, z1):
    m = trimesh.creation.box([x1 - x0, y1 - y0, z1 - z0])
    m.apply_translation([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
    return m


def main():
    base = trimesh.load(OUT / "base_status_light.stl")
    holder = trimesh.load(OUT / "ring_holder.stl")
    holder.apply_translation([0, 0, 26 - w.plate_t])
    bz = w.board_z
    xiao = boxm(-w.xiao_w / 2, w.xiao_w / 2, w.y_usb, w.y_usb + w.xiao_l, bz, bz + w.pcb_t)
    sock = boxm(-4.5, 4.5, w.y_usb - w.usb_over, w.y_usb + 7, bz + w.pcb_t, bz + w.pcb_t + w.usb_c_h)
    ph = 8.56 / 2
    plug = boxm(-6.115, 6.115, w.y_usb - w.usb_over - w.plug_l, w.y_usb - w.usb_over, w.usb_zc - ph, w.usb_zc + ph)
    rz = 26 + w.lift
    ring = trimesh.creation.annulus(w.ring_id / 2, w.ring_od / 2, w.ring_t)
    ring.apply_translation([0, 0, rz + w.ring_t / 2])
    parts = [(base, "#555", "base"), (holder, "#2a6fdb", "ring holder"), (ring, "#222", "LED ring"),
             (xiao, "#2f8f4f", "XIAO"), (sock, "#c040c0", "USB-C socket"), (plug, "#d33", "your plug")]
    fig, axs = plt.subplots(2, 1, figsize=(13, 10))
    for ax, (normal, title, col) in zip(axs, [([1, 0, 0], "Side section through the middle (x = 0); back (cable side) on the left", 1),
                                               ([0, 1, 0], "Front section through the XIAO (y = -10)", 0)]):
        origin = [0, 0, 0] if col else [0, -10, 0]
        for m, c, label in parts:
            s = m.section(normal, origin)
            if s is None:
                continue
            for i, e in enumerate(s.discrete):
                ax.plot(e[:, col], e[:, 2], color=c, lw=1.4, label=label if i == 0 else None)
        ax.axhline(8.8, color="#aaa", ls=":", lw=1)
        ax.text(-49, 7.6, "diffuser rests on the ledge here", fontsize=8, color="#777")
        ax.set_title(title)
        ax.set_aspect("equal")
        ax.grid(True, lw=0.3)
        ax.legend(loc="upper right", fontsize=8)
    fig.suptitle(f"WLED Cube for the status light: socket centre z {w.usb_zc:.1f}, plug channel to z {w.chan_top:.1f}, "
                 f"ring on the holder at z {rz:.0f}", fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT / "preview_section.png", dpi=90)


if __name__ == "__main__":
    main()
