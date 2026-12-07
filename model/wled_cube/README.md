# WLED Cube enclosure

A simpler enclosure than the water cube: everything prints in **white matte PLA**, so there's no
translucent PETG. It's MakerWorld's "WLED Cube - RGB-Würfellampe mit ESP32 D1 Mini" by Steven
(CC BY-NC, a remix of Rauks' "LED Ambient Lamp", CC BY), adapted for our parts. It's for personal
prints only.

![sections](out/preview_section.png)

## The designer's three parts

| Part | Size | Change |
|---|---|---|
| Diffuser | open box, 100 x 100 x 109.2 mm, 0.5 mm walls, printed top down on the textured plate | none |
| Base | 100 x 100 x 26 mm: a square band (z 0-8.8), a ledge the diffuser slides over, then a cone up to a 56 mm round seat | XIAO recess, plug channel, cable notch |
| Ring holder | 54.9 mm disc that drops into the seat, made for a ~50 mm ring | **replaced** (ours is 36.8 / 23.3 mm) |

## What `make_wled_cube.py` changes

The designer's D1 Mini lies on the pocket floor with its USB-C at about z 13. The tunnel to the back
only fits a small plug. Your plug body is 12.23 x 8.56 x 25.5 mm, so we:
1. **XIAO recess**: the XIAO sits 6 mm lower, on two bridges (1.5 mm of air for the wire tails, clear
   of the castellated pads), with the USB-C end at the pocket's back edge. Socket centre z 6.6.
   The USB-C half of the slot is 29.8 mm wide: the ring's wires are soldered into the edge pads
   (VUSB and GND at the USB-C end, D2 third pad on the other side) and stick out past the board
   (19.1 mm across), then bend up. The far half is board-width and centres the board. The first
   base print (2026-12-06) had the whole slot board-width, and the wires wouldn't fit.
2. **Plug channel**: 13.2 x 9.6 (the same opening as PR #14), as long as your plug.
3. **Cable notch**: 7 mm wide, up to just under the diffuser's edge, so the cable leaves straight.
4. **New ring holder**: a 3 mm disc that fills the seat flush, with a 31 mm hole for the wires and
   resistor. Three spokes carry posts that hold the ring 2 mm up, so its pads and solder are clear.
   Each spoke also has a tab that centres the ring by its hole. The LEDs end up at z 28-31.6.

Checked by `check_wled_cube.py`: no overlap between the base and the XIAO, its socket, the three
wires (out 4 mm from the edge pads, then up), the plug, a 4.4 mm cable or the seated holder. It
also checks that the Bambu lesson's boxes give the same base.

## Files

| File | In git? |
|---|---|
| `make_wled_cube.py`: reads the designer's 3MF, writes everything below | yes |
| `make_preview.py` writes `out/preview_section.png` | yes |
| `check_wled_cube.py`: fit and lesson checks | yes |
| `out/ring_holder.stl`: ours | yes |
| `out/base_status_light.stl`: the designer's base with our cuts | no (mostly their mesh) |
| `out/wled_cube_status_light.3mf`: the designer's project with both meshes swapped. Same three plates, supports and settings. **Print from this.** | no |

```
uv run model/wled_cube/make_wled_cube.py      # source: ~/Claude/status-light-models/Lamp_Base(1).3mf
uv run model/wled_cube/make_preview.py
uv run model/wled_cube/check_wled_cube.py
```

## Print (designer's profile: 0.2 mm, 2 walls, 15% infill, white matte PLA)

Open `out/wled_cube_status_light.3mf` in Bambu Studio. It was saved for a P1S: if asked, pick your
printer and keep the project's settings. The plate thumbnails are the designer's until you slice.
- **Ring** plate: our holder, flat side down, no supports. 10-15 minutes. Print it first to check
  that the ring sits on the posts and the tabs centre it.
- **Base** plate: supports on (the tunnel is open to the table). Check the preview shows the recess.
- **Diffusor** plate: unchanged, top down on the textured plate.

## Assemble
1. Thread the ring's wires and the resistor down through the holder's hole. Turn the ring so its pads
   sit between two spokes, then set it on the posts.
2. Plug the cable into the XIAO, lay the XIAO in its recess with the USB-C to the back, and press
   the cable up into the slot under the base.
3. Drop the holder into the seat (the wires drop about 3 cm to the XIAO; yours are 6-10 cm), then slide the diffuser down
   over the base until it rests on the ledge.

Measure the XIAO (board thickness, socket height and overhang) and rerun if `pcb_t`, `usb_c_h` or
`usb_over` turn out different: they are the water cube's defaults.

Lessons: the ring holder in Onshape, [LESSON_WLED_CUBE.md](LESSON_WLED_CUBE.md). The base cuts by hand in
Bambu Studio, [LESSON_BASE_BAMBU.md](LESSON_BASE_BAMBU.md).
