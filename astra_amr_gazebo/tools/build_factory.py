"""astra_factory: 60 x 40 m light-manufacturing / packaging plant (raw-material warehouse,
3 conveyor assembly lines with crossings, CNC bay, packaging, finished-goods warehouse,
QC lab, workshop, electrical room, canteen, lockers, first aid, dock doors with trailers)."""
import math, random
from worldgen_lib import *

SPAWN = (-10.0, 7.0, 0.0)
BOUNDS = (-31.0, -21.0, 31.0, 21.0)

def rack_row(ly, ru, rv0, rv1, depth_axis_pos, orient, double, rng, rack_color='rack_blue', gaps=()):
    """Pallet racking. Length runs from rv0..rv1 along 'orient' ('y' or 'x'); depth_axis_pos is the
    centre across the depth. Bays are 2.7 m. gaps = [(a,b)] length ranges left open (cross aisles)."""
    depth = 2.3 if double else 1.1
    def P(u, v):  # u across-depth offset, v along
        return (depth_axis_pos + u, v) if orient == 'y' else (v, depth_axis_pos + u)
    nb = int((rv1 - rv0) // 2.7)
    levels = [0.12, 1.62, 3.12]
    sub = [(-0.60, 1.1), (0.60, 1.1)] if double else [(0.0, 1.1)]
    for b in range(nb):
        a = rv0 + b * 2.7; e = a + 2.7
        if any(a >= g0 - 1e-6 and e <= g1 + 1e-6 for g0, g1 in gaps): continue
        # uprights
        ups = [-depth / 2, depth / 2] + ([0.0] if double else [])
        for u in ups:
            for v in (a, e):
                x, y = P(u, v); ly.box(x, y, 2.0, 0.09, 0.09, 4.0, rack_color, 0, True)
        for lz in levels:
            for u, dd in sub:
                for v in (a + 0.04, e - 0.04):
                    x, y = P(u + (0 if not double else 0), v)
                    sx, sy = (dd, 0.09) if orient == 'y' else (0.09, dd)
                    ly.box(x, y, lz, sx, sy, 0.10, 'rack_orange', 0, True)
                for k in range(2):
                    if rng.random() < (0.12 if lz < 1 else 0.3): continue
                    vc = a + 0.07 + 1.25 * (k + 0.5) + 0.05 * k + 0.06
                    x, y = P(u, vc)
                    sx, sy = (0.95, 1.2) if orient == 'y' else (1.2, 0.95)
                    ly.box(x, y, lz + 0.05 + 0.07, sx, sy, 0.14, 'pallet', 0, True)
                    hh = rng.choice([0.7, 0.9, 1.1])
                    ly.box(x, y, lz + 0.12 + hh / 2, sx - 0.05, sy - 0.05, hh, rng.choice(['cardboard', 'cardboard', 'blue', 'white']), 0, True)

def conveyor(ly, x0, x1, y, rng, rail='yellow'):
    L = x1 - x0; xc = (x0 + x1) / 2
    ly.box(xc, y, 0.19, L, 0.90, 0.38, 'steel_dark', 0, True)           # solid plinth / guard skirt
    ly.box(xc, y, 0.61, L, 0.72, 0.46, 'steel', 0, True)
    ly.box(xc, y, 0.855, L - 0.1, 0.60, 0.03, 'belt', 0, True)
    for s in (-1, 1): ly.box(xc, y + s * 0.34, 0.93, L, 0.03, 0.12, rail, 0, True)
    n = int(L // 1.3)
    for k in range(n):
        if rng.random() < 0.35: continue
        px = x0 + 0.6 + k * 1.3
        ly.box(px, y, 0.99, 0.45, 0.32, 0.24, rng.choice(['cardboard', 'white', 'blue', 'orange']), 0, True)

def bridge(ly, xa, xb, y):
    L = xb - xa; xc = (xa + xb) / 2
    ly.box(xc, y, 2.45, L + 0.4, 0.8, 0.3, 'steel', 0, True)
    ly.box(xc, y, 2.62, L + 0.4, 0.6, 0.03, 'belt', 0, True)
    for xx in (xa - 0.15, xb + 0.15):
        for s in (-1, 1): ly.box(xx, y + s * 0.38, 1.2, 0.12, 0.12, 2.4, 'yellow', 0, True)

def forklift(ly, x, y, yaw, rng, driver=True):
    ly.lbox(x, y, yaw, 0, 0, 0.55, 1.9, 1.05, 0.75, 'orange')
    ly.lbox(x, y, yaw, -0.95, 0, 0.75, 0.25, 1.0, 0.9, 'steel_dark')       # counterweight
    ly.lbox(x, y, yaw, 1.05, 0, 1.2, 0.12, 0.9, 2.4, 'steel_dark')         # mast
    for s in (-1, 1):
        ly.lbox(x, y, yaw, 1.7, s * 0.35, 0.06, 1.1, 0.12, 0.05, 'steel')    # forks
        for px in (-0.35, 0.55): ly.lbox(x, y, yaw, px, s * 0.5, 2.0, 0.07, 0.07, 1.3, 'steel_dark')
    ly.lbox(x, y, yaw, 0.1, 0, 2.7, 1.1, 1.1, 0.05, 'steel_dark')
    ly.lbox(x, y, yaw, 0.0, 0, 1.0, 0.5, 0.5, 0.35, 'black')

def trailer(ly, x, y, yaw):
    ly.lbox(x, y, yaw, 6.5, 0, 2.5, 13.0, 2.55, 2.5, 'truck')
    ly.lbox(x, y, yaw, 6.5, 0, 0.7, 12.0, 2.3, 0.4, 'steel_dark')
    ly.lbox(x, y, yaw, 0.1, 0, 1.6, 0.3, 2.4, 1.2, 'steel_dark')

def build(seed=7):
    rng = random.Random(seed)
    S = Layer('factory_structure'); R = Layer('factory_racking'); P = Layer('factory_production')
    A = Layer('factory_amenities'); H = Layer('factory_people'); X = Layer('factory_exterior'); M = Layer('factory_markings')
    layers = [S, R, P, A, H, X, M]
    z0, WH, t = 0.0, 8.0, 0.30

    # ---------------- shell
    wall(S, (-30, 20), (30, 20), t, WH, z0, [(-2, 1.8)], 'cladding')
    wall(S, (-30, -20), (30, -20), t, WH, z0, [(-27, 3.2), (-23, 3.2), (-19, 3.2)], 'cladding', head=4.2)
    wall(S, (30, -20), (30, 20), t, WH, z0, [(-14, 3.2), (-9, 3.2), (-4, 3.2)], 'cladding', head=4.2)
    wall(S, (-30, -20), (-30, 20), t, WH, z0, [], 'cladding')
    # clerestory band (visual look only; above robot)
    # interior floor (visual)
    S.box(0, 0, 0.0025, 59.7, 39.7, 0.005, 'floor_ind', 0, False)
    # columns (0.5 m, yellow guard)
    for cx in (-12, 0, 12):
        for cy in (15, 7, -1, -9, -17):
            S.box(cx, cy, 4.0, 0.5, 0.5, 8.0, 'steel', 0, True); S.box(cx, cy, 0.4, 0.62, 0.62, 0.8, 'yellow', 0, True)
    # roof trusses + lamps (visual only, far above robot)
    for tx in range(-25, 30, 10): S.box(tx, 0, 7.4, 0.3, 40, 0.5, 'steel_dark', 0, False)
    for ty in range(-15, 20, 10): S.box(0, ty, 7.7, 60, 0.3, 0.3, 'steel_dark', 0, False)
    # internal partitions
    wall(S, (-19, -20), (-19, 20), 0.20, WH, z0, [(-14, 3.6), (0, 3.6), (12, 3.6)], 'wall_dark')
    wall(S, (14, -20), (14, 20), 0.20, WH, z0, [(-12, 3.6), (-5, 3.6), (9.75, 1.8)], 'wall_dark')

    # ---------------- raw-material warehouse (x -30..-19)
    rack_row(R, 0, -12.0, 18.0, -29.0, 'y', False, rng, gaps=[(-1.5 - 1.2, 1.5 + 1.5)])
    rack_row(R, 0, -12.0, 18.0, -24.8, 'y', True, rng, 'rack_blue', gaps=[(-1.5 - 1.2, 1.5 + 1.5)])
    rack_row(R, 0, -12.0, 18.0, -20.65, 'y', False, rng, gaps=[(-1.5 - 1.2, 1.5 + 1.5)])
    # receiving staging pallets near docks
    for (px, py) in [(-28.0, -17.2), (-26.8, -17.2), (-22.0, -17.0), (-21.0, -16.0), (-25.5, -14.5)]:
        P.box(px, py, 0.07, 1.2, 1.0, 0.14, 'pallet', 0, True)
        hh = rng.choice([0.8, 1.2, 1.5]); P.box(px, py, 0.14 + hh / 2, 1.15, 0.95, hh, rng.choice(['cardboard', 'blue', 'white']), 0, True)
    forklift(P, -24.0, -11.8, math.radians(90), rng)
    # ---------------- production hall (x -19..14)
    lines_y = [11.0, 3.0, -5.0]
    segs = [(-16.0, -6.2), (-3.8, 3.8), (6.2, 11.0)]
    stations = {0: [-14.0, -11.0, -8.0], 1: [-2.2, 2.2], 2: [8.6]}
    for ly_y in lines_y:
        for (a, b) in segs: conveyor(P, a, b, ly_y, rng)
        for (a, b) in [(-6.2, -3.8), (3.8, 6.2)]: bridge(P, a, b, ly_y)
        for si, xs in stations.items():
            for sx in xs:
                for s in (1, -1):
                    P.box(sx, ly_y + s * 1.55, 0.45, 1.6, 0.7, 0.9, 'steel', 0, True)           # bench
                    P.box(sx, ly_y + s * 1.55, 0.92, 1.6, 0.7, 0.04, 'wood', 0, True)
                    P.box(sx, ly_y + s * 1.55, 1.25, 0.5, 0.2, 0.5, 'steel_dark', 0, True)   # tool crate
                    if rng.random() < 0.85:
                        person(H, sx + rng.uniform(-0.3, 0.3), ly_y + s * 0.95, -s * math.pi / 2, 0, 'stand',
                               rng.choice(['shirt_b', 'shirt_g', 'shirt_w']), 'jeans', hat=rng.random() < 0.6, vest=True, rng=rng)
    # CNC bay along north wall
    for k, cx in enumerate([-14, -9, -4, 1, 6, 11]):
        P.box(cx, 18.4, 1.0, 3.0, 2.2, 2.0, 'steel', 0, True); P.box(cx, 17.35, 0.45, 3.0, 0.1, 0.9, 'yellow', 0, True)
        P.box(cx + 1.0, 17.2, 1.35, 0.5, 0.3, 0.5, 'black', 0, True)
        P.cyl(cx - 1.9, 18.9, 0.35, 0.35, 0.7, 'steel_dark', True)
        if k != 3: person(H, cx + 0.8, 16.5, math.pi / 2, 0, 'stand', 'shirt_g', 'jeans', hat=True, vest=False, rng=rng)
    # packaging area
    for k, tx in enumerate([-15, -11, -7, -3]):
        P.box(tx, -12.0, 0.45, 2.4, 0.9, 0.9, 'steel', 0, True); P.box(tx, -12.0, 0.92, 2.4, 0.9, 0.04, 'white', 0, True)
        P.box(tx, -12.0, 1.1, 0.5, 0.4, 0.3, 'cardboard', 0, True)
        person(H, tx, -10.9, -math.pi / 2, 0, 'stand', 'shirt_r' if k % 2 else 'shirt_w', 'trousers', hat=False, vest=True, rng=rng)
    for wx in (-12, -4):   # stretch wrappers + staged pallets
        P.box(wx, -17.2, 0.05, 1.6, 1.4, 0.1, 'steel_dark', 0, True)
        P.box(wx + 0.8, -17.2, 1.2, 0.3, 0.3, 2.4, 'yellow', 0, True)
    for k, px in enumerate([-16.5, -9.5, -1.5]):
        P.box(px, -15.8, 0.07, 1.2, 1.0, 0.14, 'pallet', 0, True); P.box(px, -15.8, 0.14 + 0.6, 1.15, 0.95, 1.2, 'cardboard', 0, True)
    # robot cell (caged), gate on north side
    cx0, cy0, cx1, cy1 = 2.0, -17.0, 8.0, -10.5
    for (p1, p2, ops) in [((cx0, cy1), (cx1, cy1), [(5.0, 1.2)]), ((cx0, cy0), (cx1, cy0), []), ((cx0, cy0), (cx0, cy1), []), ((cx1, cy0), (cx1, cy1), [])]:
        wall(P, p1, p2, 0.04, 1.8, 0, ops, 'yellow', head=99)
    P.cyl(5.0, -13.8, 0.4, 0.4, 0.8, 'steel_dark', True)
    P.box(5.0, -13.8, 1.1, 0.25, 0.25, 0.9, 'orange', 0, True); P.box(5.4, -13.8, 1.6, 0.9, 0.2, 0.2, 'orange', 0, True)
    P.box(6.9, -15.5, 0.07, 1.2, 1.0, 0.14, 'pallet', 0, True); P.box(6.9, -15.5, 0.6, 1.1, 0.9, 1.0, 'cardboard', 0, True)
    # ---------------- finished-goods warehouse (x 14..30, y -20..-0.5)
    rack_row(R, 0, -18.0, -3.0, 17.15, 'y', True, rng, 'rack_orange', gaps=[(-12.0, -9.3)])
    rack_row(R, 0, -18.0, -3.0, 22.45, 'y', True, rng, 'rack_orange', gaps=[(-12.0, -9.3)])
    wall(S, (14, -0.5), (30, -0.5), 0.20, WH, z0, [], 'wall_dark')
    for (py, n) in [(-14, 2), (-9, 1), (-4, 3)]:   # dock staging pallets
        for k in range(n):
            px = 27.0 + 0.0 * k; yy = py + (k - (n - 1) / 2) * 1.3
            if abs(yy - py) < 0.01 or True:
                P.box(px, yy + 1.7, 0.07, 1.0, 1.2, 0.14, 'pallet', 0, True); P.box(px, yy + 1.7, 0.7, 0.95, 1.15, 1.2, rng.choice(['cardboard', 'white']), 0, True)
    forklift(P, 20.0, -2.2, math.radians(180), rng)
    # ---------------- amenities block
    wall(A, (14, 8.9), (30, 8.9), 0.20, 3.2, z0, [(17, 1.0), (23, 1.4), (28, 1.0)], 'wall')      # corridor south wall
    wall(A, (14, 10.6), (30, 10.6), 0.20, 3.2, z0, [(17, 1.6), (26, 1.0)], 'wall')                # corridor north wall
    wall(A, (20, -0.5), (20, 8.9), 0.20, 3.2, z0, [], 'wall'); wall(A, (26, -0.5), (26, 8.9), 0.20, 3.2, z0, [], 'wall')
    wall(A, (22.9, 10.6), (22.9, 19.85), 0.20, 3.2, z0, [(17.5, 1.0)], 'wall'); wall(A, (22.9, 15.0), (30, 15.0), 0.20, 3.2, z0, [], 'wall')
    wall(A, (14, 19.85), (30, 19.85), 0.20, 3.2, z0, [], 'wall')
    # ceilings over the rooms (visual)
    # QC lab
    for k, yy in enumerate((1.2, 3.6)): A.box(15.0, yy + 1.0, 0.45, 0.9, 2.0, 0.9, 'steel', 0, True)
    A.box(17.6, 6.0, 0.4, 1.4, 1.1, 0.8, 'stainless', 0, True); A.box(17.6, 6.0, 1.3, 0.2, 0.2, 1.0, 'steel_dark', 0, True)
    A.box(19.4, 4.0, 0.9, 0.5, 3.0, 1.8, 'steel', 0, True)
    person(H, 16.6, 2.8, 0, 0, 'stand', 'shirt_w', 'trousers', rng=rng)
    # workshop
    A.box(20.5, 4.0, 0.45, 0.7, 6.5, 0.9, 'wood_dark', 0, True)
    A.box(23.6, 1.5, 0.7, 2.0, 0.9, 1.4, 'steel', 0, True); A.cyl(24.8, 5.5, 0.6, 0.35, 1.2, 'steel_dark', True)
    A.box(25.3, 7.8, 1.0, 1.0, 0.6, 2.0, 'red', 0, True)
    person(H, 22.5, 3.3, math.pi, 0, 'stand', 'shirt_b', 'jeans', hat=False, vest=True, rng=rng)
    # electrical / compressor
    for k in range(4): A.box(26.5 + 0.75 * k + 0.3, 8.4, 1.05, 0.7, 0.6, 2.1, 'steel_dark', 0, True)
    A.cyl(28.4, 3.0, 0.8, 0.55, 1.6, 'blue', True); A.box(28.8, 0.5, 0.6, 1.0, 0.8, 1.2, 'steel', 0, True)
    # canteen: 2 columns x 3 rows, 1.0 m clear aisles between table rows
    for r in range(3):
        for c in range(2):
            tx, ty = 17.0 + c * 2.6, 12.4 + r * 2.4
            table(A, tx, ty, 2.0, 0.8, 0, 0.75, 0, 'white', legs='four')
            for s in (-1, 1): A.box(tx, ty + s * 0.7, 0.23, 2.0, 0.28, 0.46, 'steel_dark', 0, True)
    A.box(18.5, 19.4, 0.5, 6.0, 0.7, 1.0, 'stainless', 0, True); A.box(14.7, 17.0, 0.9, 0.8, 0.9, 1.8, 'red', 0, True)
    for (px, py, ya) in [(15.2, 12.4, 0.0), (15.2, 14.8, 0.0), (21.9, 14.8, math.pi), (20.8, 17.2, math.pi)]:
        person(H, px, py, ya, 0, 'stand', rng.choice(['shirt_b', 'shirt_g', 'shirt_r']), 'jeans', rng=rng)
    # lockers (skip the door at x=26) + bench + WC cubicles
    for k in range(10):
        lx = 23.4 + k * 0.62
        if 25.3 < lx < 26.7: continue
        A.box(lx, 11.15, 0.9, 0.6, 0.5, 1.8, 'blue', 0, True)
    for k in range(10): A.box(23.4 + k * 0.62, 14.7, 0.9, 0.6, 0.5, 1.8, 'blue', 0, True)
    A.box(26.5, 13.0, 0.23, 3.0, 0.4, 0.46, 'wood', 0, True)
    # first aid
    A.box(28.2, 17.4, 0.3, 0.9, 2.0, 0.6, 'white', 0, True); A.box(23.5, 19.4, 0.9, 0.5, 0.8, 1.8, 'white', 0, True)

    # ---------------- exterior trailers (visual + physical)
    for tx in (-27, -23, -19): trailer(X, tx, -20.5, -math.pi / 2)
    for ty in (-14, -9, -4): trailer(X, 30.5, ty, 0.0)
    # ---------------- floor markings (visual only, below the robot band)
    for ly_y in lines_y:
        for s in (1, -1): M.box(0, ly_y + s * 4.0, 0.006, 56, 0.1, 0.004, 'yellow', 0, False)
    M.box(-24.5, 0, 0.006, 0.12, 40, 0.004, 'safety_green', 0, False)
    M.box(0, 15.0, 0.006, 56, 0.12, 0.004, 'safety_green', 0, False)
    # ---------------- more people: warehouse pickers + forklift driver
    person(H, -26.7, 6.0, -math.pi / 2, 0, 'stand', 'shirt_w', 'jeans', hat=True, vest=True, rng=rng)
    person(H, -22.4, -6.0, math.pi / 2, 0, 'stand', 'shirt_g', 'jeans', hat=True, vest=True, rng=rng)
    person(H, 19.8, -6.5, math.pi, 0, 'stand', 'shirt_b', 'trousers', hat=True, vest=True, rng=rng)

    lights = [(0, 0, 30, -1, 0)] + [(x, y, 6.5, 0.8, 30) for x in (-24, -8, 8, 24) for y in (-12, 0, 12)]
    targets = [('warehouse_aisle', -27.0, 5.0), ('warehouse_aisle2', -22.4, 8.0), ('dock_south', -27.0, -18.0),
               ('line_A_aisle', -10.0, 7.0), ('line_C_aisle', -10.0, -1.0), ('cnc_bay', -2.0, 15.5), ('packaging', -9.0, -14.0),
               ('goods_aisle', 19.8, -8.0), ('goods_staging', 26.0, -9.0), ('corridor_east', 28.0, 9.75),
               ('canteen', 19.0, 13.6), ('qc_lab', 17.0, 4.0), ('workshop', 22.5, 5.5), ('lockers', 26.5, 12.0), ('first_aid', 26.0, 17.5)]
    return dict(name='astra_factory', layers=layers, lights=lights, bounds=BOUNDS, spawn=SPAWN, targets=targets,
                floors=[('astra_factory', 0.0, (-30.0, -20.0, 30.0, 20.0))])
