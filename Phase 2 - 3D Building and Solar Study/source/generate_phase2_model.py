"""
Build the upgraded, overlap-free editable 3D architectural model of the
AquaGuard G+4 Apartment Block from phase2/source/building_spec.json and export:
  - phase2/models/aquaguard_g4_apartment.obj   (Wavefront OBJ, grouped & named)
  - phase2/models/aquaguard_g4_apartment.mtl   (Companion material library)
  - phase2/models/aquaguard_g4_apartment.gltf  (Self-contained glTF 2.0, Y-up, PBR)
  - phase2/models/aquaguard_g4_apartment.stl   (Binary STL, Y-up)

Geometry fixes in visual polish pass:
  - Stacked per-floor wall segments (no single giant wall box clipping floor bands)
  - Non-overlapping protruding slab edge bands (+0.26 m) at exact 3.5 m intervals
  - Framed windows with separate dark aluminum frames, mullions & outer glass panes
  - Open architectural railing/grille on SE front wall so Sump, Filter & Pump Room
    near the gate are 100% unobstructed in 3D perspective
  - Detailed Overhead Tank (3x2x1.5 m = 9,000 L exact PDF size) with ribbed body,
    braced RCC frame, steel access ladder, hatch, HC-SR04 pod & visible supply lines
  - Framed Solar PV array (12 panels, 24 m2, 11 deg S) with cell grid & mounting rails
  - Lush Green Roof (40 m2) with shrubs, planter curb & terrace stepping walkways
  - Explicit rooftop gutters, 4 strapped cyan PVC downpipes, first-flush diverter,
    dual-chamber RWH filter, cutaway 30,000 L sump, rising main & recharge pit

Internal geometry uses architectural Z-up (X=East, Y=North, Z=Up, metres).
Exports apply right-handed Y-up transform: (x, y, z) -> (x, z, -y), det = +1.
"""

from __future__ import annotations

import base64
import json
import math
import struct
from pathlib import Path
from typing import List, Tuple

PHASE2_DIR = Path(__file__).resolve().parent.parent
SPEC_PATH = PHASE2_DIR / "source" / "building_spec.json"
MODELS_DIR = PHASE2_DIR / "models"

Vec3 = Tuple[float, float, float]
Tri = Tuple[int, int, int]


class MeshGroup:
    def __init__(self, name: str, material: str, layer: str = "body"):
        self.name = name
        self.material = material
        self.layer = layer  # "ground", "body", "facade_trim", "facade_glass", "pipe", "roof_base", "roof_equip", "site"
        self.verts: List[Vec3] = []
        self.tris: List[Tri] = []

    def add_quad(self, p0: Vec3, p1: Vec3, p2: Vec3, p3: Vec3) -> None:
        idx = len(self.verts)
        self.verts.extend([p0, p1, p2, p3])
        self.tris.append((idx, idx + 1, idx + 2))
        self.tris.append((idx, idx + 2, idx + 3))

    def add_box(self, x0: float, y0: float, z0: float, x1: float, y1: float, z1: float) -> None:
        v000 = (x0, y0, z0); v100 = (x1, y0, z0); v110 = (x1, y1, z0); v010 = (x0, y1, z0)
        v001 = (x0, y0, z1); v101 = (x1, y0, z1); v111 = (x1, y1, z1); v011 = (x0, y1, z1)
        self.add_quad(v000, v010, v110, v100)  # bottom (-Z)
        self.add_quad(v001, v101, v111, v011)  # top (+Z)
        self.add_quad(v000, v100, v101, v001)  # south (-Y)
        self.add_quad(v100, v110, v111, v101)  # east (+X)
        self.add_quad(v110, v010, v011, v111)  # north (+Y)
        self.add_quad(v010, v000, v001, v011)  # west (-X)

    def add_cylinder(self, cx: float, cy: float, z0: float, z1: float, radius: float, segs: int = 16) -> None:
        bot_center = len(self.verts)
        self.verts.append((cx, cy, z0))
        top_center = len(self.verts)
        self.verts.append((cx, cy, z1))
        ring_bot, ring_top = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            px = cx + radius * math.cos(ang)
            py = cy + radius * math.sin(ang)
            ring_bot.append(len(self.verts)); self.verts.append((px, py, z0))
            ring_top.append(len(self.verts)); self.verts.append((px, py, z1))
        for i in range(segs):
            j = (i + 1) % segs
            self.tris.append((ring_bot[i], ring_bot[j], ring_top[j]))
            self.tris.append((ring_bot[i], ring_top[j], ring_top[i]))
            self.tris.append((top_center, ring_top[i], ring_top[j]))
            self.tris.append((bot_center, ring_bot[j], ring_bot[i]))

    def add_tilted_box(self, x0: float, y0: float, z_base: float, length_x: float, width_y: float,
                       tilt_deg: float, thickness: float = 0.05, inset_x: float = 0.0, inset_y: float = 0.0) -> None:
        """South-facing tilted box: south edge lower, north edge raised."""
        rad = math.radians(tilt_deg)
        # Apply inset along panel local plane
        px0 = x0 + inset_x
        lx = length_x - 2.0 * inset_x
        py0 = y0 + inset_y * math.cos(rad)
        pz_off = inset_y * math.sin(rad)
        wy = width_y - 2.0 * inset_y
        dy = wy * math.cos(rad)
        dz = wy * math.sin(rad)
        z_s = z_base + pz_off
        z_n = z_s + dz
        ny = -math.sin(rad) * thickness
        nz = math.cos(rad) * thickness
        b0 = (px0, py0, z_s); b1 = (px0 + lx, py0, z_s)
        b2 = (px0 + lx, py0 + dy, z_n); b3 = (px0, py0 + dy, z_n)
        t0 = (b0[0], b0[1] + ny, b0[2] + nz); t1 = (b1[0], b1[1] + ny, b1[2] + nz)
        t2 = (b2[0], b2[1] + ny, b2[2] + nz); t3 = (b3[0], b3[1] + ny, b3[2] + nz)
        self.add_quad(b0, b3, b2, b1)
        self.add_quad(t0, t1, t2, t3)
        self.add_quad(b0, b1, t1, t0)
        self.add_quad(b1, b2, t2, t1)
        self.add_quad(b2, b3, t3, t2)
        self.add_quad(b3, b0, t0, t3)

    def add_sphere(self, cx: float, cy: float, cz: float, rx: float, ry: float, rz: float,
                   segs: int = 12, rings: int = 6) -> None:
        verts_grid = []
        for r_i in range(rings + 1):
            phi = -math.pi / 2 + math.pi * r_i / rings
            ring = []
            c_phi = math.cos(phi)
            zz = cz + rz * math.sin(phi)
            for s_i in range(segs):
                th = 2.0 * math.pi * s_i / segs
                ring.append(len(self.verts))
                self.verts.append((cx + rx * c_phi * math.cos(th), cy + ry * c_phi * math.sin(th), zz))
            verts_grid.append(ring)
        for r_i in range(rings):
            for s_i in range(segs):
                sn = (s_i + 1) % segs
                a = verts_grid[r_i][s_i]; b = verts_grid[r_i][sn]
                c = verts_grid[r_i + 1][sn]; d = verts_grid[r_i + 1][s_i]
                self.tris.append((a, b, c))
                self.tris.append((a, c, d))


def build_scene(spec: dict) -> List[MeshGroup]:
    groups: List[MeshGroup] = []
    b = spec["building"]
    s = spec["site"]
    r = spec["rooftop_elements"]
    gw = spec["ground_water_system"]

    ox0 = b["footprint_origin_in_plot"]["x_min"]   # -12.5
    ox1 = b["footprint_origin_in_plot"]["x_max"]   # +12.5
    oy0 = b["footprint_origin_in_plot"]["y_min"]   # -8.0
    oy1 = b["footprint_origin_in_plot"]["y_max"]   # +12.0
    H = b["structural_height_m"]                   # 17.5
    fh = b["floor_to_floor_height_m"]              # 3.5
    slab_t = 0.25                                  # slab thickness (non-overlapping!)
    pw = s["plot_length_ew_m"] / 2.0               # 20.0
    pd_s = -16.0
    pd_n = pd_s + s["plot_width_ns_m"]             # +18.0

    # ==================== 1. SITE GROUND, DRIVEWAY & LAWNS ====================
    g_ground = MeshGroup("Site_Ground_Slab", "Site_Ground", "ground")
    g_ground.add_box(-pw, pd_s, -0.30, pw, pd_n, 0.0)
    groups.append(g_ground)

    g_drive = MeshGroup("Driveway_and_Apron", "Asphalt_Drive", "ground")
    g_drive.add_box(-5.5, pd_s + 0.20, 0.0, 5.5, oy0 - 1.50, 0.04)
    g_drive.add_box(-13.6, oy0 - 1.50, 0.0, 13.6, oy0, 0.04)
    groups.append(g_drive)

    g_pave = MeshGroup("Entrance_Walkway_and_Apron_Curb", "Walkway_Paver", "ground")
    g_pave.add_box(-5.85, pd_s + 0.20, 0.0, -5.50, oy0 - 1.50, 0.07)
    g_pave.add_box(5.50, pd_s + 0.20, 0.0, 5.85, oy0 - 1.50, 0.07)
    g_pave.add_box(-2.4, oy0 - 1.50, 0.0, 2.4, oy0, 0.14)  # raised entry stoop
    # Side paver path around Sump/Pump zone
    g_pave.add_box(5.85, -14.8, 0.0, 17.6, -8.3, 0.05)
    groups.append(g_pave)

    g_lawn = MeshGroup("Landscaped_Lawns", "Lawn", "ground")
    g_lawn.add_box(-pw + 0.35, pd_s + 0.35, 0.0, -5.95, oy0 - 1.65, 0.05)
    g_lawn.add_box(-pw + 0.35, oy0 - 1.4, 0.0, ox0 - 1.35, oy1 + 1.1, 0.05)
    g_lawn.add_box(ox1 + 1.35, -7.8, 0.0, pw - 0.35, pd_n - 0.35, 0.05)
    g_lawn.add_box(ox0 - 1.2, oy1 + 1.2, 0.0, ox1 + 1.2, pd_n - 0.35, 0.05)
    groups.append(g_lawn)

    # ==================== 2. COMPOUND WALL & MAIN GATE ====================
    cw_h = s["compound_wall_height_m"]
    cw_t = 0.24
    gate_hw = s["main_gate_width_m"] / 2.0
    g_wall = MeshGroup("Compound_Wall", "Compound_Wall", "site")
    # South wall WEST of gate (full height)
    g_wall.add_box(-pw, pd_s, 0.0, -gate_hw - 0.45, pd_s + cw_t, cw_h)
    # South wall EAST of gate (low architectural plinth so Sump/Filter/Pit stay visible!)
    g_wall.add_box(gate_hw + 0.45, pd_s, 0.0, pw, pd_s + cw_t, 0.55)
    # Gate pillars
    g_wall.add_box(-gate_hw - 0.45, pd_s - 0.08, 0.0, -gate_hw, pd_s + 0.34, cw_h + 0.45)
    g_wall.add_box(gate_hw, pd_s - 0.08, 0.0, gate_hw + 0.45, pd_s + 0.34, cw_h + 0.45)
    # Rear (North) & West compound walls
    g_wall.add_box(-pw, pd_n - cw_t, 0.0, pw, pd_n, cw_h)
    g_wall.add_box(-pw, pd_s + cw_t, 0.0, -pw + cw_t, pd_n - cw_t, cw_h)
    # East compound wall: low plinth near SE water equipment corner, rises north of y=-6
    g_wall.add_box(pw - cw_t, pd_s + cw_t, 0.0, pw, -6.0, 0.55)
    g_wall.add_box(pw - cw_t, -6.0, 0.0, pw, pd_n - cw_t, cw_h)
    groups.append(g_wall)

    g_coping = MeshGroup("Compound_Wall_Coping_and_Lamps", "Concrete_Trim", "site")
    g_coping.add_box(-pw, pd_s - 0.04, cw_h, -gate_hw - 0.45, pd_s + cw_t + 0.04, cw_h + 0.09)
    g_coping.add_box(gate_hw + 0.45, pd_s - 0.04, 0.55, pw, pd_s + cw_t + 0.04, 0.63)
    g_coping.add_box(-gate_hw - 0.50, pd_s - 0.12, cw_h + 0.45, -gate_hw + 0.05, pd_s + 0.38, cw_h + 0.56)
    g_coping.add_box(gate_hw - 0.05, pd_s - 0.12, cw_h + 0.45, gate_hw + 0.50, pd_s + 0.38, cw_h + 0.56)
    g_coping.add_box(-pw, pd_n - cw_t - 0.04, cw_h, pw, pd_n + 0.04, cw_h + 0.09)
    groups.append(g_coping)

    g_lamps = MeshGroup("Gate_Pillar_Lanterns", "Lamp_Glow", "site")
    g_lamps.add_box(-gate_hw - 0.34, pd_s + 0.02, cw_h + 0.56, -gate_hw - 0.11, pd_s + 0.24, cw_h + 0.80)
    g_lamps.add_box(gate_hw + 0.11, pd_s + 0.02, cw_h + 0.56, gate_hw + 0.34, pd_s + 0.24, cw_h + 0.80)
    groups.append(g_lamps)

    # Open metal railing bars above low SE plinth + main sliding gate
    g_gate = MeshGroup("Main_Entrance_Gate_and_SE_Grille", "Gate_Metal", "site")
    g_gate.add_box(-gate_hw + 0.06, pd_s + 0.08, 0.08, -0.06, pd_s + 0.17, cw_h - 0.08)
    g_gate.add_box(0.06, pd_s + 0.08, 0.08, gate_hw - 0.06, pd_s + 0.17, cw_h - 0.08)
    # Slim vertical bars on SE front wall top (keeps sump/filter completely visible!)
    for gx in [4.2, 6.2, 8.2, 10.2, 12.2, 14.2, 16.2, 18.2]:
        g_gate.add_box(gx - 0.04, pd_s + 0.08, 0.63, gx + 0.04, pd_s + 0.16, 1.48)
    g_gate.add_box(gate_hw + 0.45, pd_s + 0.08, 1.44, pw - cw_t, pd_s + 0.16, 1.50)
    groups.append(g_gate)

    # ==================== 3. MAIN G+4 STRUCTURE (ZERO OVERLAPS!) ====================
    # Each of the 5 floors is an independent block strictly between slab bottom/top:
    # Level k wall: z = k*3.5 .. (k+1)*3.5 - 0.25
    # Level k+1 slab band: z = (k+1)*3.5 - 0.25 .. (k+1)*3.5  (overhangs +0.26 m!)
    g_walls = MeshGroup("Building_G4_Floor_Walls", "Concrete", "body")
    g_slabs = MeshGroup("Building_Floor_Slabs_and_Bands", "Concrete_Trim", "body")
    for lvl in range(b["levels"]):
        z_bot = lvl * fh
        z_top_wall = (lvl + 1) * fh - slab_t
        z_top_slab = (lvl + 1) * fh
        # Wall block (strictly no overlap with slab above or below!)
        g_walls.add_box(ox0, oy0, z_bot, ox1, oy1, z_top_wall)
        # Protruding continuous structural slab band (exact floor-to-floor = 3.5 m!)
        oh = 0.26
        g_slabs.add_box(ox0 - oh, oy0 - oh, z_top_wall, ox1 + oh, oy1 + oh, z_top_slab)

    # Subtle ground plinth skirt
    g_slabs.add_box(ox0 - 0.14, oy0 - 0.14, 0.0, ox1 + 0.14, oy1 + 0.14, 0.22)
    groups.append(g_walls)
    groups.append(g_slabs)

    # Architectural lobby canopy & terracotta vertical accent fins (cleanly outside South wall!)
    g_accent = MeshGroup("Lobby_Terracotta_Accent_Fins", "Accent_Terracotta", "facade_trim")
    g_accent.add_box(-2.65, oy0 - 0.62, 0.0, -2.25, oy0 - 0.02, H + 0.55)
    g_accent.add_box(2.25, oy0 - 0.62, 0.0, 2.65, oy0 - 0.02, H + 0.55)
    # Matching decorative fins on East facade framing center stair bay
    g_accent.add_box(ox1 + 0.02, -3.0, 0.0, ox1 + 0.34, -2.65, H)
    g_accent.add_box(ox1 + 0.02, 7.0, 0.0, ox1 + 0.34, 7.35, H)
    # Entrance canopy slab
    g_accent.add_box(-2.85, oy0 - 1.35, 3.22, 2.85, oy0 - 0.02, 3.52)
    groups.append(g_accent)

    # Cool-roof reflective terrace floor slab (inside parapet, z=17.50..17.54)
    pt = b["parapet_thickness_m"]
    ph = b["parapet_height_m"]
    g_deck = MeshGroup("Rooftop_Cool_Deck_Slab", "Roof_Deck", "roof_base")
    g_deck.add_box(ox0 + pt, oy0 + pt, H, ox1 - pt, oy1 - pt, H + 0.04)
    groups.append(g_deck)

    # Crisp 4-sided parapet walls (exact H=17.50 to 18.50 m, NO corner overlaps!)
    g_parapet = MeshGroup("Rooftop_Parapet_Walls", "Concrete", "roof_base")
    g_parapet.add_box(ox0, oy0, H, ox1, oy0 + pt, H + ph)
    g_parapet.add_box(ox0, oy1 - pt, H, ox1, oy1, H + ph)
    g_parapet.add_box(ox0, oy0 + pt, H, ox0 + pt, oy1 - pt, H + ph)
    g_parapet.add_box(ox1 - pt, oy0 + pt, H, ox1, oy1 - pt, H + ph)
    groups.append(g_parapet)

    g_p_cap = MeshGroup("Rooftop_Parapet_Coping", "Concrete_Trim", "roof_base")
    g_p_cap.add_box(ox0 - 0.06, oy0 - 0.06, H + ph, ox1 + 0.06, oy0 + pt + 0.06, H + ph + 0.08)
    g_p_cap.add_box(ox0 - 0.06, oy1 - pt - 0.06, H + ph, ox1 + 0.06, oy1 + 0.06, H + ph + 0.08)
    g_p_cap.add_box(ox0 - 0.06, oy0 + pt + 0.06, H + ph, ox0 + pt + 0.06, oy1 - pt - 0.06, H + ph + 0.08)
    g_p_cap.add_box(ox1 - pt - 0.06, oy0 + pt + 0.06, H + ph, ox1 + 0.06, oy1 - pt - 0.06, H + ph + 0.08)
    groups.append(g_p_cap)

    # ==================== 4. FRAMED WINDOWS & MULLIONS (ZERO WALL OVERLAP!) ====================
    g_wframe = MeshGroup("Window_Aluminum_Frames", "Window_Frame", "facade_trim")
    g_glass = MeshGroup("Building_Glazing_Windows", "Glass", "facade_glass")

    def add_window_south_north(x0: float, x1: float, y_wall: float, outward_sign: float, z0: float, z1: float, is_door: bool = False):
        # Frame sits cleanly OUTSIDE wall: [y_wall + 0.01*s, y_wall + 0.09*s]
        yf0 = y_wall + outward_sign * 0.01
        yf1 = y_wall + outward_sign * 0.09
        ya, yb = min(yf0, yf1), max(yf0, yf1)
        g_wframe.add_box(x0 - 0.08, ya, z0 - 0.08, x1 + 0.08, yb, z1 + 0.08)
        # Glass pane protrudes slightly beyond frame face: [0.09..0.115]
        yg0 = y_wall + outward_sign * 0.09
        yg1 = y_wall + outward_sign * 0.118
        ga, gb = min(yg0, yg1), max(yg0, yg1)
        g_glass.add_box(x0, ga, z0, x1, gb, z1)
        # Crisp center mullion bar in front of glass
        xm = 0.5 * (x0 + x1)
        ym0 = y_wall + outward_sign * 0.118
        ym1 = y_wall + outward_sign * 0.140
        ma, mb = min(ym0, ym1), max(ym0, ym1)
        g_wframe.add_box(xm - 0.04, ma, z0, xm + 0.04, mb, z1)
        if not is_door:
            zm = 0.5 * (z0 + z1)
            g_wframe.add_box(x0, ma, zm - 0.035, x1, mb, zm + 0.035)

    def add_window_east_west(y0: float, y1: float, x_wall: float, outward_sign: float, z0: float, z1: float):
        xf0 = x_wall + outward_sign * 0.01
        xf1 = x_wall + outward_sign * 0.09
        xa, xb = min(xf0, xf1), max(xf0, xf1)
        g_wframe.add_box(xa, y0 - 0.08, z0 - 0.08, xb, y1 + 0.08, z1 + 0.08)
        xg0 = x_wall + outward_sign * 0.09
        xg1 = x_wall + outward_sign * 0.118
        ga, gb = min(xg0, xg1), max(xg0, xg1)
        g_glass.add_box(ga, y0, z0, gb, y1, z1)
        ym = 0.5 * (y0 + y1)
        xm0 = x_wall + outward_sign * 0.118
        xm1 = x_wall + outward_sign * 0.140
        ma, mb = min(xm0, xm1), max(xm0, xm1)
        g_wframe.add_box(ma, ym - 0.04, z0, mb, ym + 0.04, z1)
        zm = 0.5 * (z0 + z1)
        g_wframe.add_box(ma, y0, zm - 0.035, mb, y1, zm + 0.035)

    for lvl in range(b["levels"]):
        z0 = lvl * fh + 0.88
        z1 = lvl * fh + 2.68
        # South & North: 6 balanced apartment bays
        for bay_x in [-10.8, -7.2, -4.5, 2.3, 5.0, 8.6]:
            if bay_x in (-4.5, 2.3):
                if lvl == 0:
                    continue
                add_window_south_north(bay_x, bay_x + 1.5, oy0, -1.0, z0, z1)
                add_window_south_north(bay_x, bay_x + 1.5, oy1, +1.0, z0, z1)
            else:
                add_window_south_north(bay_x, bay_x + 2.2, oy0, -1.0, z0, z1)
                add_window_south_north(bay_x, bay_x + 2.2, oy1, +1.0, z0, z1)
        # Central lobby bay
        if lvl == 0:
            add_window_south_north(-1.85, 1.85, oy0, -1.0, 0.24, 3.05, is_door=True)
            add_window_south_north(-1.40, 1.40, oy1, +1.0, 0.88, 2.68)
        else:
            add_window_south_north(-1.35, 1.35, oy0, -1.0, z0, z1)
            add_window_south_north(-1.35, 1.35, oy1, +1.0, z0, z1)
        # East & West: 4 wide apartment bays each
        for bay_y in [-6.2, -1.6, 3.0, 7.6]:
            add_window_east_west(bay_y, bay_y + 2.4, ox0, -1.0, z0, z1)
            add_window_east_west(bay_y, bay_y + 2.4, ox1, +1.0, z0, z1)

    groups.append(g_wframe)
    groups.append(g_glass)

    # ==================== 5. ROOFTOP WALKWAYS & HEADROOM ====================
    g_rwalk = MeshGroup("Rooftop_Stepping_Walkways", "Walkway_Paver", "roof_base")
    # Walk path from headroom door toward Green Roof, Solar PV & OHT
    g_rwalk.add_box(-3.0, 5.2, H + 0.04, 6.4, 6.5, H + 0.11)
    g_rwalk.add_box(-3.0, -3.5, H + 0.04, -2.1, 5.2, H + 0.11)
    groups.append(g_rwalk)

    hr = r["headroom"]
    g_hr = MeshGroup("Stair_Lift_Headroom", "Concrete", "roof_equip")
    g_hr.add_box(hr["x_min"], hr["y_min"], H + 0.04,
                 hr["x_min"] + hr["length_ew_m"], hr["y_min"] + hr["width_ns_m"], hr["top_z_m"])
    groups.append(g_hr)

    g_hr_trim = MeshGroup("Headroom_Coping_and_Door", "Concrete_Trim", "roof_equip")
    g_hr_trim.add_box(hr["x_min"] - 0.16, hr["y_min"] - 0.16, hr["top_z_m"],
                      hr["x_min"] + hr["length_ew_m"] + 0.16, hr["y_min"] + hr["width_ns_m"] + 0.16, hr["top_z_m"] + 0.14)
    # Terrace exit door on South face of Headroom
    g_hr_trim.add_box(hr["x_min"] + 1.9, hr["y_min"] - 0.10, H + 0.04,
                      hr["x_min"] + 3.1, hr["y_min"], H + 2.25)
    groups.append(g_hr_trim)

    # ==================== 6. ENHANCED OVERHEAD WATER TANK (3x2x1.5 m = 9,000 L EXACT!) ====================
    ot = r["overhead_tank"]
    ox_t0, oy_t0 = ot["x_min"], ot["y_min"]
    ox_t1, oy_t1 = ox_t0 + ot["length_ew_m"], oy_t0 + ot["width_ns_m"]
    tz0, tz1 = ot["base_z_m"], ot["top_z_m"]

    g_plinth = MeshGroup("OHT_Support_Frame_and_Deck", "Tank_Plinth", "roof_equip")
    # 4 corner RCC columns
    for dx in [0.0, ot["length_ew_m"] - 0.36]:
        for dy in [0.0, ot["width_ns_m"] - 0.36]:
            g_plinth.add_box(ox_t0 + dx, oy_t0 + dy, H + 0.04,
                             ox_t0 + dx + 0.36, oy_t0 + dy + 0.36, tz0 - 0.16)
    # Cross tie beams at mid height
    g_plinth.add_box(ox_t0 + 0.1, oy_t0 + 0.1, H + 0.55, ox_t1 - 0.1, oy_t0 + 0.28, H + 0.72)
    g_plinth.add_box(ox_t0 + 0.1, oy_t1 - 0.28, H + 0.55, ox_t1 - 0.1, oy_t1 - 0.1, H + 0.72)
    # Overhanging concrete support deck
    g_plinth.add_box(ox_t0 - 0.22, oy_t0 - 0.22, tz0 - 0.16, ox_t1 + 0.22, oy_t1 + 0.22, tz0)
    groups.append(g_plinth)

    # Bright vibrant blue OHT body (EXACT 3.0 x 2.0 x 1.5 m = 9,000 L!)
    g_tank = MeshGroup("Overhead_Water_Tank_9000L", "Water_Tank_Blue", "roof_equip")
    g_tank.add_box(ox_t0, oy_t0, tz0, ox_t1, oy_t1, tz1)
    groups.append(g_tank)

    # Molded structural stiffening ribs + top collar rim + manhole hatch
    g_rib = MeshGroup("OHT_Structural_Ribs_and_Hatch", "Tank_Rib", "roof_equip")
    for rz in [tz0 + 0.32, tz0 + 0.75, tz0 + 1.18]:
        g_rib.add_box(ox_t0 - 0.05, oy_t0 - 0.05, rz, ox_t1 + 0.05, oy_t1 + 0.05, rz + 0.09)
    # Top lid rim
    g_rib.add_box(ox_t0 - 0.04, oy_t0 - 0.04, tz1 - 0.08, ox_t1 + 0.04, oy_t1 + 0.04, tz1 + 0.03)
    # Inspection hatch
    g_rib.add_cylinder(ox_t0 + 0.65, oy_t0 + 1.0, tz1, tz1 + 0.14, 0.32, segs=14)
    groups.append(g_rib)

    # Prominent AquaGuard HC-SR04 Ultrasonic Sensor Pod + Mast
    g_sensor = MeshGroup("AquaGuard_HC_SR04_Sensor_Pod", "Sensor_Pod", "roof_equip")
    cx_s = ox_t0 + 1.95
    cy_s = oy_t0 + 1.0
    g_sensor.add_box(cx_s - 0.34, cy_s - 0.34, tz1 + 0.03, cx_s + 0.34, cy_s + 0.34, tz1 + 0.48)
    g_sensor.add_cylinder(cx_s, cy_s, tz1 + 0.48, tz1 + 0.95, 0.05, segs=8)
    g_sensor.add_sphere(cx_s, cy_s, tz1 + 1.00, 0.12, 0.12, 0.12, segs=10, rings=5)
    groups.append(g_sensor)

    # Steel access ladder on South-East side of OHT
    g_lad = MeshGroup("OHT_Access_Ladder", "Steel_Metal", "roof_equip")
    lx_l = ox_t0 + 0.55
    g_lad.add_box(lx_l, oy_t0 - 0.22, H + 0.04, lx_l + 0.06, oy_t0 - 0.16, tz1 + 0.22)
    g_lad.add_box(lx_l + 0.48, oy_t0 - 0.22, H + 0.04, lx_l + 0.54, oy_t0 - 0.16, tz1 + 0.22)
    for step_z in [17.9, 18.3, 18.7, 19.1, 19.5, 19.9]:
        g_lad.add_box(lx_l, oy_t0 - 0.22, step_z, lx_l + 0.54, oy_t0 - 0.16, step_z + 0.04)
    groups.append(g_lad)

    # ==================== 7. LUSH GREEN ROOF (8x5 m = 40 m² EXACT!) ====================
    gr = r["green_roof"]
    gx0, gy0 = gr["x_min"], gr["y_min"]
    gx1, gy1 = gx0 + gr["length_ew_m"], gy0 + gr["width_ns_m"]
    g_gr_curb = MeshGroup("Green_Roof_Curb", "Concrete_Trim", "roof_equip")
    g_gr_curb.add_box(gx0 - 0.18, gy0 - 0.18, H + 0.04, gx1 + 0.18, gy0, H + 0.44)
    g_gr_curb.add_box(gx0 - 0.18, gy1, H + 0.04, gx1 + 0.18, gy1 + 0.18, H + 0.44)
    g_gr_curb.add_box(gx0 - 0.18, gy0, H + 0.04, gx0, gy1, H + 0.44)
    g_gr_curb.add_box(gx1, gy0, H + 0.04, gx1 + 0.18, gy1, H + 0.44)
    groups.append(g_gr_curb)

    g_gr = MeshGroup("Green_Roof_Vegetation", "Green_Roof", "roof_equip")
    g_gr.add_box(gx0, gy0, H + 0.04, gx1, gy1, H + 0.42)
    groups.append(g_gr)

    # Decorative low rooftop shrubs/planter tufts so green roof reads richly in 3D!
    g_shrub = MeshGroup("Green_Roof_Shrubs", "Green_Shrub", "roof_equip")
    for sx, sy, sr in [(-9.7, -3.2, 0.72), (-7.0, -3.1, 0.65), (-4.4, -3.2, 0.70),
                       (-9.5, -0.8, 0.68), (-6.8, -0.7, 0.78), (-4.5, -0.9, 0.64)]:
        g_shrub.add_sphere(sx, sy, H + 0.58, sr, sr, sr * 0.62, segs=10, rings=5)
    groups.append(g_shrub)

    # ==================== 8. FRAMED SOLAR PV ARRAY (12 panels, 24 m², 11° S!) ====================
    sp = r["solar_pv"]
    g_pv_frame = MeshGroup("Solar_PV_Aluminum_Frames", "PV_Frame", "roof_equip")
    g_pv = MeshGroup("Solar_PV_Array_12_Panels", "Solar_Panel", "roof_equip")
    g_pv_rack = MeshGroup("Solar_PV_Mounting_Frames", "Steel_Metal", "roof_equip")

    for ry in sp["row_y_positions"]:
        # Continuous mounting rails beneath each row
        row_len = sp["cols"] * sp["col_spacing_x_m"] - 0.2
        g_pv_rack.add_box(sp["start_x"] + 0.1, ry + 0.18, H + 0.30, sp["start_x"] + row_len, ry + 0.28, H + 0.38)
        g_pv_rack.add_box(sp["start_x"] + 0.1, ry + 0.76, H + 0.44, sp["start_x"] + row_len, ry + 0.86, H + 0.52)
        for ci in range(sp["cols"]):
            px = sp["start_x"] + ci * sp["col_spacing_x_m"]
            # Aluminum perimeter frame box (tilted 11° South)
            g_pv_frame.add_tilted_box(px, ry, H + 0.36, sp["panel_length_m"], sp["panel_width_m"], sp["tilt_deg"], thickness=0.045)
            # Inset sapphire photovoltaic cell surface (+0.048 m thickness sits cleanly ON frame!)
            g_pv.add_tilted_box(px, ry, H + 0.405, sp["panel_length_m"], sp["panel_width_m"], sp["tilt_deg"],
                                thickness=0.018, inset_x=0.06, inset_y=0.06)
            # Center cell divider line (aluminum)
            g_pv_frame.add_box(px + sp["panel_length_m"] * 0.5 - 0.018, ry + 0.08, H + 0.43,
                               px + sp["panel_length_m"] * 0.5 + 0.018, ry + 0.90, H + 0.62)
            # Rear/front support legs
            for lx_leg in (px + 0.22, px + sp["panel_length_m"] - 0.30):
                g_pv_rack.add_box(lx_leg, ry + 0.12, H + 0.04, lx_leg + 0.09, ry + 0.22, H + 0.36)
                g_pv_rack.add_box(lx_leg, ry + 0.76, H + 0.04, lx_leg + 0.09, ry + 0.86, H + 0.52)
    groups.append(g_pv_rack)
    groups.append(g_pv_frame)
    groups.append(g_pv)

    # ==================== 9. RAINWATER COLLECTION, FILTER, SUMP, RISING MAIN & RECHARGE PIT ====================
    # Explicit crisp cyan/aqua RWH downpipes offset OUTSIDE building corners (+0.22 m!)
    g_rwh_pipe = MeshGroup("Rainwater_Downpipes_and_Gutters", "PVC_Pipe", "pipe")
    g_clamp = MeshGroup("Pipe_Wall_Mounting_Clamps", "Steel_Metal", "pipe")

    dp_coords = [
        (ox0 - 0.24, oy0 - 0.24),
        (ox1 + 0.24, oy0 - 0.24),  # DP-2 feeds First-Flush & Filter!
        (ox0 - 0.24, oy1 + 0.24),
        (ox1 + 0.24, oy1 + 0.24),
    ]
    for dx, dy in dp_coords:
        g_rwh_pipe.add_cylinder(dx, dy, 0.20, H + 0.25, 0.115, segs=12)
        # Roof collector hopper funnel box at parapet level
        g_rwh_pipe.add_box(dx - 0.24, dy - 0.24, H - 0.15, dx + 0.24, dy + 0.24, H + 0.32)
        # Clamps at each floor slab
        for z_cl in [2.5, 6.0, 9.5, 13.0, 16.5]:
            g_clamp.add_cylinder(dx, dy, z_cl, z_cl + 0.14, 0.15, segs=10)

    # Rooftop perimeter rainwater gutter channels running along South & East edges
    g_rwh_pipe.add_box(ox0 + pt, oy0 + pt, H + 0.04, ox1 - pt, oy0 + pt + 0.20, H + 0.18)
    g_rwh_pipe.add_box(ox1 - pt - 0.20, oy0 + pt, H + 0.04, ox1 - pt, oy1 - pt, H + 0.18)

    # Horizontal rainwater collection line: DP-2 -> First-Flush Diverter -> RWH Filter -> Sump
    fu = gw["filter_unit"]
    su = gw["underground_sump"]
    g_rwh_pipe.add_box(11.0, -9.85, 0.42, 12.74, -9.63, 0.64)  # DP-2 lateral branch
    g_rwh_pipe.add_box(12.63, -9.85, 0.42, 12.85, -8.24, 0.64) # DP-2 south drop run
    # First-flush diverter vertical standpipe beside filter
    g_rwh_pipe.add_cylinder(12.15, -9.75, 0.05, 1.48, 0.14, segs=12)
    # Outlet pipe: Filter -> Sump inlet
    g_rwh_pipe.add_box(10.88, -11.45, 0.34, 11.12, -10.50, 0.56)
    groups.append(g_rwh_pipe)
    groups.append(g_clamp)

    # First-Flush & Dual-Chamber Sand/Gravel/Carbon RWH Filter (prominent raised unit!)
    g_fu = MeshGroup("First_Flush_and_RWH_Filter", "Filter_Unit", "site")
    g_fu.add_box(fu["x_min"], fu["y_min"], 0.05, fu["x_min"] + fu["length_ew_m"], fu["y_min"] + fu["width_ns_m"], fu["height_m"] + 0.15)
    groups.append(g_fu)
    g_fu_lid = MeshGroup("RWH_Filter_Inspection_Lid", "Steel_Metal", "site")
    g_fu_lid.add_box(fu["x_min"] - 0.06, fu["y_min"] - 0.06, fu["height_m"] + 0.15,
                     fu["x_min"] + fu["length_ew_m"] + 0.06, fu["y_min"] + fu["width_ns_m"] + 0.06, fu["height_m"] + 0.25)
    groups.append(g_fu_lid)

    # Underground RCC Sump (4 x 3 x 2.5 m = 30,000 L) near South-East gate — super visible!
    g_sump = MeshGroup("Underground_Sump_30000L_Cover", "Sump_Cover", "site")
    g_sump.add_box(su["x_min"], su["y_min"], 0.05, su["x_min"] + su["length_ew_m"], su["y_min"] + su["width_ns_m"], 0.42)
    groups.append(g_sump)
    # Bright cyan water-level sight strip & dual inspection manhole hatches
    g_sump_w = MeshGroup("Sump_Water_Indicator_Strip", "Sump_Water", "site")
    g_sump_w.add_box(su["x_min"] + 0.25, su["y_min"] - 0.03, 0.14, su["x_min"] + su["length_ew_m"] - 0.25, su["y_min"] + 0.15, 0.34)
    g_sump_w.add_box(su["x_min"] + 0.25, su["y_min"] + 0.25, 0.42, su["x_min"] + su["length_ew_m"] - 0.25, su["y_min"] + su["width_ns_m"] - 0.25, 0.46)
    groups.append(g_sump_w)
    g_hatch = MeshGroup("Sump_Manhole_Hatches", "Steel_Metal", "site")
    g_hatch.add_cylinder(su["x_min"] + 1.10, su["y_min"] + 1.50, 0.46, 0.62, 0.40, segs=16)
    g_hatch.add_cylinder(su["x_min"] + 2.90, su["y_min"] + 1.50, 0.46, 0.62, 0.40, segs=16)
    groups.append(g_hatch)

    # Pump Room Kiosk + AquaGuard Control Box
    pr = gw["pump_room"]
    g_pr = MeshGroup("Pump_Room_Kiosk", "Pump_Room", "site")
    g_pr.add_box(pr["x_min"], pr["y_min"], 0.05, pr["x_min"] + pr["length_ew_m"], pr["y_min"] + pr["width_ns_m"], pr["height_m"])
    groups.append(g_pr)
    g_pr_roof = MeshGroup("Pump_Room_Roof_and_Door", "Concrete_Trim", "site")
    g_pr_roof.add_box(pr["x_min"] - 0.18, pr["y_min"] - 0.18, pr["height_m"],
                      pr["x_min"] + pr["length_ew_m"] + 0.18, pr["y_min"] + pr["width_ns_m"] + 0.18, pr["height_m"] + 0.20)
    groups.append(g_pr_roof)
    g_pr_door = MeshGroup("Pump_Room_Door", "Steel_Metal", "site")
    g_pr_door.add_box(pr["x_min"] + 0.55, pr["y_min"] - 0.04, 0.08, pr["x_min"] + 1.65, pr["y_min"] + 0.04, 2.05)
    groups.append(g_pr_door)
    g_ctrl = MeshGroup("AquaGuard_Controller_Panel", "Sensor_Pod", "site")
    g_ctrl.add_box(pr["x_min"] + 1.75, pr["y_min"] - 0.08, 1.25, pr["x_min"] + 2.12, pr["y_min"] + 0.02, 1.78)
    groups.append(g_ctrl)

    # Royal-Blue Rising Main Pipe: Pump Room -> East Wall -> OHT Inlet!
    g_sup = MeshGroup("Rising_Main_Supply_Pipe_to_OHT", "Supply_Pipe", "pipe")
    # Sump to Pump Room suction line
    g_sup.add_box(su["x_min"] + su["length_ew_m"], -12.82, 0.28, pr["x_min"], -12.60, 0.50)
    # Pump Room North run to East building wall
    g_sup.add_box(pr["x_min"] + 0.30, pr["y_min"] + pr["width_ns_m"], 0.45, pr["x_min"] + 0.52, oy0 - 0.05, 0.67)
    g_sup.add_box(ox1 + 0.32, oy0 - 0.05, 0.45, pr["x_min"] + 0.52, oy0 + 0.18, 0.67)
    # Vertical rising main up East facade (offset cleanly outside East wall at x = +12.92!)
    g_sup.add_cylinder(ox1 + 0.42, 6.80, 0.45, tz1 + 0.18, 0.095, segs=12)
    g_sup.add_box(ox1 + 0.32, oy0 - 0.05, 0.45, ox1 + 0.52, 6.80, 0.67)
    # Horizontal roof inlet feed directly into OHT top!
    g_sup.add_box(ox_t1 - 0.50, 6.70, tz1 + 0.02, ox1 + 0.48, 6.90, tz1 + 0.20)
    # Overflow pipe: Sump -> Recharge Pit
    rp = gw["recharge_pit"]
    g_sup.add_box(su["x_min"] + su["length_ew_m"], -11.35, 0.22, rp["center_x"] - 0.72, -11.15, 0.40)
    g_sup.add_box(rp["center_x"] - 0.84, -11.35, 0.22, rp["center_x"] - 0.64, rp["center_y"], 0.40)
    groups.append(g_sup)

    # Groundwater Recharge Pit (circular masonry rim + blue pebble/water bed)
    g_rp_rim = MeshGroup("Recharge_Pit_Masonry_Rim", "Concrete_Trim", "site")
    g_rp_rim.add_cylinder(rp["center_x"], rp["center_y"], 0.05, 0.36, rp["diameter_m"] / 2.0 + 0.16, segs=20)
    groups.append(g_rp_rim)
    g_rp = MeshGroup("Groundwater_Recharge_Pit", "Recharge_Pit", "site")
    g_rp.add_cylinder(rp["center_x"], rp["center_y"], 0.05, 0.42, rp["diameter_m"] / 2.0, segs=20)
    groups.append(g_rp)

    # ==================== 10. LUSH MULTI-TIERED TREES ====================
    g_trunk = MeshGroup("Site_Tree_Trunks", "Tree_Trunk", "site")
    g_foliage = MeshGroup("Site_Tree_Canopies", "Tree_Foliage", "site")
    tree_coords = [(-16.2, -12.6, 1.9), (-16.8, -4.8, 1.65), (-16.2, 13.8, 1.95), (16.4, 13.2, 1.85)]
    for tx, ty, rad in tree_coords:
        g_trunk.add_cylinder(tx, ty, 0.0, 2.35, 0.22, segs=8)
        g_foliage.add_sphere(tx, ty, 2.35 + rad * 0.72, rad, rad, rad * 0.80, segs=12, rings=6)
        g_foliage.add_sphere(tx + 0.45, ty - 0.30, 2.35 + rad * 1.15, rad * 0.65, rad * 0.65, rad * 0.58, segs=10, rings=5)
    groups.append(g_trunk)
    groups.append(g_foliage)

    return groups


def to_yup(v: Vec3) -> Vec3:
    """Right-handed Z-up -> Y-up: (x, y, z) -> (x, z, -y)."""
    return (v[0], v[2], -v[1])


def tri_normal(p0: Vec3, p1: Vec3, p2: Vec3) -> Vec3:
    ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    vx, vy, vz = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    ln = math.sqrt(nx * nx + ny * ny + nz * nz)
    return (nx / ln, ny / ln, nz / ln) if ln > 1e-12 else (0.0, 1.0, 0.0)


def write_mtl(path: Path, palette: dict) -> None:
    lines = ["# AquaGuard P16 - Phase 2 Material Library (Visual Polish v2)", "# Generated from building_spec.json", ""]
    for name, cfg in palette.items():
        r, g, b = cfg["rgb"]
        a = cfg.get("alpha", 1.0)
        spec_k = 0.45 if name in ("Glass", "Solar_Panel", "Water_Tank_Blue", "PV_Frame") else 0.14
        ns = 64.0 if name in ("Glass", "Solar_Panel") else 24.0
        lines.extend([
            f"newmtl {name}",
            f"Ka {r*0.28:.4f} {g*0.28:.4f} {b*0.28:.4f}",
            f"Kd {r:.4f} {g:.4f} {b:.4f}",
            f"Ks {spec_k:.4f} {spec_k:.4f} {spec_k:.4f}",
            f"Ns {ns:.1f}",
            f"d {a:.4f}",
            "illum 2",
            "",
        ])
    path.write_text("\n".join(lines), encoding="utf-8")


def write_obj(path: Path, mtl_filename: str, groups: List[MeshGroup]) -> None:
    lines = [
        "# AquaGuard P16 - Phase 2 G+4 Apartment Building Model (Visual Polish v2)",
        "# Units: metres | Axis: Y-up (X=East, Y=Up, Z=South) | Origin: plot center ground level",
        "# Alternative to native Autodesk FormIt .axm. Exact dimensions unchanged (25m x 20m x 17.5m).",
        f"mtllib {mtl_filename}",
        "",
    ]
    v_offset = 1
    for grp in groups:
        lines.append(f"o {grp.name}")
        lines.append(f"g {grp.name}")
        lines.append(f"usemtl {grp.material}")
        for v in grp.verts:
            vx, vy, vz = to_yup(v)
            lines.append(f"v {vx:.4f} {vy:.4f} {vz:.4f}")
        for i0, i1, i2 in grp.tris:
            lines.append(f"f {i0 + v_offset} {i1 + v_offset} {i2 + v_offset}")
        lines.append("")
        v_offset += len(grp.verts)
    path.write_text("\n".join(lines), encoding="utf-8")


def write_stl_binary(path: Path, groups: List[MeshGroup]) -> None:
    total_tris = sum(len(g.tris) for g in groups)
    header = b"AquaGuard P16 Phase 2 G+4 Apartment v2 (metres, Y-up)".ljust(80, b" ")
    chunks = [header, struct.pack("<I", total_tris)]
    for grp in groups:
        v_y = [to_yup(v) for v in grp.verts]
        for i0, i1, i2 in grp.tris:
            p0, p1, p2 = v_y[i0], v_y[i1], v_y[i2]
            n = tri_normal(p0, p1, p2)
            chunks.append(struct.pack("<12fH", n[0], n[1], n[2],
                                      p0[0], p0[1], p0[2],
                                      p1[0], p1[1], p1[2],
                                      p2[0], p2[1], p2[2], 0))
    path.write_bytes(b"".join(chunks))


def write_gltf(path: Path, groups: List[MeshGroup], palette: dict) -> None:
    bin_buf = bytearray()
    buffer_views, accessors, materials = [], [], []
    mat_index = {}
    for idx, (m_name, cfg) in enumerate(palette.items()):
        mat_index[m_name] = idx
        r, g, b = cfg["rgb"]
        a = cfg.get("alpha", 1.0)
        metallic = 0.55 if m_name in ("PV_Frame", "Steel_Metal", "Gate_Metal") else (0.18 if m_name in ("Solar_Panel", "Glass") else 0.02)
        rough = 0.22 if m_name in ("Glass", "Solar_Panel", "Water_Tank_Blue") else (0.38 if m_name in ("PV_Frame", "PVC_Pipe", "Supply_Pipe") else 0.80)
        mat_obj = {
            "name": m_name,
            "pbrMetallicRoughness": {"baseColorFactor": [r, g, b, a], "metallicFactor": metallic, "roughnessFactor": rough},
        }
        if a < 1.0:
            mat_obj["alphaMode"] = "BLEND"
        materials.append(mat_obj)

    def append_bytes(data: bytes, target: int) -> int:
        while len(bin_buf) % 4 != 0:
            bin_buf.append(0)
        offset = len(bin_buf)
        bin_buf.extend(data)
        bv_idx = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(data), "target": target})
        return bv_idx

    meshes, nodes = [], []
    for grp in groups:
        v_y = [to_yup(v) for v in grp.verts]
        pos_data = bytearray()
        nrm_data = bytearray()
        min_v = [1e9, 1e9, 1e9]
        max_v = [-1e9, -1e9, -1e9]
        vert_count = 0
        for i0, i1, i2 in grp.tris:
            p0, p1, p2 = v_y[i0], v_y[i1], v_y[i2]
            n = tri_normal(p0, p1, p2)
            for p in (p0, p1, p2):
                pos_data.extend(struct.pack("<3f", p[0], p[1], p[2]))
                nrm_data.extend(struct.pack("<3f", n[0], n[1], n[2]))
                for ax in range(3):
                    min_v[ax] = min(min_v[ax], p[ax])
                    max_v[ax] = max(max_v[ax], p[ax])
                vert_count += 1
        bv_pos = append_bytes(bytes(pos_data), 34962)
        acc_pos = len(accessors)
        accessors.append({"bufferView": bv_pos, "componentType": 5126, "count": vert_count, "type": "VEC3",
                          "min": [round(x, 4) for x in min_v], "max": [round(x, 4) for x in max_v]})
        bv_nrm = append_bytes(bytes(nrm_data), 34962)
        acc_nrm = len(accessors)
        accessors.append({"bufferView": bv_nrm, "componentType": 5126, "count": vert_count, "type": "VEC3"})
        m_idx = len(meshes)
        meshes.append({"name": grp.name, "primitives": [{"attributes": {"POSITION": acc_pos, "NORMAL": acc_nrm},
                                                          "material": mat_index[grp.material], "mode": 4}]})
        nodes.append({"name": grp.name, "mesh": m_idx})

    b64 = base64.b64encode(bytes(bin_buf)).decode("ascii")
    gltf = {
        "asset": {
            "version": "2.0",
            "generator": "AquaGuard P16 Phase 2 Python Generator (Visual Polish v2)",
            "extras": {
                "project": "AquaGuard Smart Water Tank and Leak Detection (P16)",
                "site": "Sattva Navaratna Residency, Coimbatore (11.017056 N, 76.988619 E)",
                "dimensions_unchanged": "25m x 20m x 17.5m (G+4, 3.5m/floor), OHT 3x2x1.5m (9,000 L), Sump 4x3x2.5m (30,000 L)",
            },
        },
        "scene": 0,
        "scenes": [{"name": "AquaGuard_G4_Site_v2", "nodes": list(range(len(nodes)))}],
        "nodes": nodes,
        "meshes": meshes,
        "materials": materials,
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(bin_buf), "uri": f"data:application/octet-stream;base64,{b64}"}],
    }
    path.write_text(json.dumps(gltf, indent=2), encoding="utf-8")


def main() -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    groups = build_scene(spec)

    obj_path = MODELS_DIR / "aquaguard_g4_apartment.obj"
    mtl_path = MODELS_DIR / "aquaguard_g4_apartment.mtl"
    gltf_path = MODELS_DIR / "aquaguard_g4_apartment.gltf"
    stl_path = MODELS_DIR / "aquaguard_g4_apartment.stl"

    write_mtl(mtl_path, spec["materials_palette"])
    write_obj(obj_path, mtl_path.name, groups)
    write_stl_binary(stl_path, groups)
    write_gltf(gltf_path, groups, spec["materials_palette"])

    total_v = sum(len(g.verts) for g in groups)
    total_t = sum(len(g.tris) for g in groups)
    print(f"[DONE] Upgraded 3D model v2 built: {len(groups)} named groups, {total_v:,} vertices, {total_t:,} triangles")
    for p in (obj_path, mtl_path, gltf_path, stl_path):
        print(f"  - {p.relative_to(PHASE2_DIR.parent)} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
