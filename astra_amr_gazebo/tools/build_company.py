"""astra_company: 3-storey corporate office, 48 x 30 m footprint, floor height 3.6 m.
 Ground : double-height lobby + reception, cafeteria & kitchen (west), conference/training rooms (east)
 Floor 1: open-plan offices (west), cell offices on a narrow 1.3 m corridor (east), lobby balcony
 Floor 2: open-plan + collaboration (west), executive suite + boardroom (east), meeting rooms
 Core    : 2 elevators (closed doors), stair (2 flights), WCs, janitor, IT riser; ring corridor 2.4 m."""
import math, random
from worldgen_lib import *

FH = 3.6                      # floor-to-floor
WH = 3.3                      # wall height above each floor (slab = 0.3)
FLOORS = [0.0, FH, 2 * FH]
BOUNDS = (-25.0, -16.0, 25.0, 16.0)
SPAWNS = {0: (0.0, -11.0, 0.0), 1: (6.2, 3.0, FH), 2: (-6.2, 3.0, 2 * FH)}

def facade(L, z0, f):
    ops_s = [(0.0, 3.0)] if f == 0 else []
    ops_n = [(-16.0, 1.4)] if f == 0 else []
    glass_wall(L, (-24, -15), (24, -15), 0.30, WH, z0, ops_s, head=2.4)
    glass_wall(L, (-24, 15), (24, 15), 0.30, WH, z0, ops_n, head=2.4)
    glass_wall(L, (24, -15), (24, 15), 0.30, WH, z0)
    glass_wall(L, (-24, -15), (-24, 15), 0.30, WH, z0)

def core(L, z0, f, rng):
    t = 0.20
    rect_walls(L, -5, -6, 5, 6, t, WH, z0, {'N': [(-2.5, 1.0), (2.5, 1.0)], 'S': [(-2.4, 1.2)], 'W': [(0.0, 0.9)], 'E': [(0.0, 0.9)]})
    wall(L, (-5, 1.5), (5, 1.5), t, WH, z0); wall(L, (-5, -1.5), (5, -1.5), t, WH, z0)
    wall(L, (0, 1.5), (0, 6), t, WH, z0)                                   # WC men | women
    wall(L, (-1.6, -1.5), (-1.6, 1.5), t, WH, z0); wall(L, (1.6, -1.5), (1.6, 1.5), t, WH, z0)
    wall(L, (0, -6), (0, -1.5), t, WH, z0)                                 # stair | elevators
    # elevator doors (closed stainless panels; cars are not modelled)
    for ex in (1.4, 3.6): L.box(ex, -6.0, z0 + 1.05, 1.2, 0.12, 2.1, 'stainless', 0, True)
    L.box(2.5, -4.6, z0 + 1.65, 4.4, 2.2, 3.3, 'wall_dark', 0, True)       # shaft block
    L.box(0.0, 0.0, z0 + 1.65, 3.0, 2.8, 3.3, 'wall_dark', 0, True)        # riser block
    # WC fit-out (stall partitions start 0.15 above floor)
    for sx0 in (-5, 0):
        for k in range(1, 4): L.box(sx0 + 0.2 + k * 1.15, 5.0, z0 + 1.1, 0.04, 1.7, 1.9, 'tile_wc', 0, True)
        L.box(sx0 + 2.5, 1.85, z0 + 0.45, 2.6, 0.5, 0.9, 'white', 0, True)
    # janitor + IT closets
    L.box(-3.9, 0.9, z0 + 0.9, 0.9, 0.5, 1.8, 'steel', 0, True); L.box(3.9, 0.9, z0 + 0.9, 0.9, 0.5, 2.0, 'steel_dark', 0, True)
    # stair: two flights + landing (ground and floor 1 only)
    if f < 2:
        n, tread, rise = 10, 0.28, 0.171
        for i in range(n):                                              # flight A: climbs toward +y
            top = (i + 1) * rise; y = -5.7 + i * tread + tread / 2
            L.box(-3.6, y, z0 + top / 2, 2.2, tread, top, 'concrete', 0, True)
        L.box(-2.4, -2.25, z0 + 1.71 / 2 + 0.045, 4.6, 1.3, 1.80, 'concrete', 0, True)    # landing
        for i in range(n):                                              # flight B: climbs toward -y
            top = 1.80 + (i + 1) * rise; y = -1.6 - i * tread - tread / 2
            L.box(-1.25, y, z0 + top / 2, 2.3, tread, top, 'concrete', 0, True)
    # guard rails around slab holes on floors 1 and 2 (stair void edge)
    if f >= 1: L.box(-2.4, -4.45, z0 + 0.65, 4.7, 0.05, 1.1, 'steel', 0, True)

def ring_partitions(L, z0, f):
    t = 0.15
    wall(L, (-7.4, -8.4), (-7.4, 8.4), t, WH, z0, [(0.0, 2.4), (-6.0, 1.4), (6.0, 1.4)], 'wall')
    wall(L, (7.4, -8.4), (7.4, 8.4), t, WH, z0, [(0.0, 2.4)], 'wall')
    wall(L, (-7.4, 8.4), (7.4, 8.4), t, WH, z0, [(-5.0, 1.0), (0.0, 1.0), (5.0, 1.0)], 'wall')
    if f == 2: wall(L, (-7.4, -8.4), (7.4, -8.4), t, WH, z0, [(-5.0, 1.0), (0.0, 1.0), (5.0, 1.0)], 'wall')
    else: wall(L, (-7.4, -8.4), (7.4, -8.4), t, WH, z0, [(-4.2, 3.4), (4.2, 3.4)], 'wall')
    for xx in (-2.5, 2.5):
        wall(L, (xx, 8.4), (xx, 14.85), t, WH, z0, [], 'wall')
        if f == 2: wall(L, (xx, -14.85), (xx, -8.4), t, WH, z0, [], 'wall')

def meeting_room(L, H, x0, y0, x1, y1, z0, rng, people=2, orient='x'):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, d = (min(3.0, x1 - x0 - 1.4), 1.1) if (x1 - x0) >= (y1 - y0) else (1.1, min(3.0, y1 - y0 - 1.4))
    table(L, cx, cy, w, d, z0, 0.74, 0.0, 'wood_dark', legs='panel')
    k = 0
    for s in (-1, 1):
        for q in range(2):
            off = (-0.8 + q * 1.6)
            px, py = (cx + off, cy + s * (d / 2 + 0.35)) if w >= d else (cx + s * (w / 2 + 0.35), cy + off)
            chair(L, px, py, 0, z0)
    L.box(cx, y1 - 0.15, z0 + 1.2, min(2.4, x1 - x0 - 0.6), 0.05, 1.2, 'white', 0, True) if (x1 - x0) >= 3 else None

def build(seed=11):
    rng = random.Random(seed)
    layers = []
    SH = Layer('company_shell'); layers.append(SH)
    # ------------- slabs (top at FH, 2FH, 3FH); holes for stair, shafts and lobby void
    stair_hole = (-4.8, -4.4, 0.0, -1.5); sh1 = (0.4, -5.8, 2.4, -3.5); sh2 = (2.6, -5.8, 4.6, -3.5)
    void = (-6.0, -13.6, 6.0, -9.4)
    slab_with_holes(SH, -24, -15, 24, 15, FH, 0.3, [stair_hole, sh1, sh2, void], 'concrete')
    slab_with_holes(SH, -24, -15, 24, 15, 2 * FH, 0.3, [stair_hole, sh1, sh2], 'concrete')
    SH.box(0, 0, 3 * FH - 0.15, 48, 30, 0.3, 'wall_dark', 0, False, 0.30)       # roof (visual only, translucent)
    SH.box(0, 0, 0.0025, 47.7, 29.7, 0.005, 'floor_off', 0, False)
    # lobby void balustrade at floor 1
    xs0, ys0, xs1, ys1 = void
    for (p1, p2) in [((xs0, ys0), (xs1, ys0)), ((xs0, ys1), (xs1, ys1)), ((xs0, ys0), (xs0, ys1)), ((xs1, ys0), (xs1, ys1))]:
        wall(SH, p1, p2, 0.05, 1.1, FH, [], 'glass', head=99)
    # parapet
    # elevator/stair/ground fit-outs are per floor below
    people = []
    for f, z0 in enumerate(FLOORS):
        L = Layer(f'company_floor{f}'); H = Layer(f'company_people_f{f}'); layers += [L, H]
        facade(L, z0, f); core(L, z0, f, rng); ring_partitions(L, z0, f)
        # ---- ring corridor details: plants + extinguisher cabinets
        for (px, py) in [(-6.6, 7.6), (6.6, 7.6), (6.6, -7.6), (-6.6, -7.6)]: plant(L, px, py, z0, 0.2)
        # ---- north rooms (center block)
        for k, (x0, x1) in enumerate([(-7.4, -2.5), (-2.5, 2.5), (2.5, 7.4)]):
            if f == 0 and k == 1:  # IT helpdesk
                for i in range(2): desk(L, x0 + 1.2 + i * 1.5, 13.3, math.pi, z0, chair_side=-1)
                L.box(0, 9.5, z0 + 0.9, 3.0, 0.5, 1.8, 'steel', 0, True)
            elif f == 2 and k == 1:
                table(L, 0, 12.2, 3.2, 1.2, z0, 0.74, 0, 'wood_dark')
                for xx in (-1.0, 1.0):
                    for s in (-1, 1): chair(L, xx, 12.2 + s * 0.95, 0, z0)
            else:
                meeting_room(L, H, x0 + 0.1, 8.5, x1 - 0.1, 14.7, z0, rng)
        # ---- wings
        if f == 0: ground_wings(L, H, z0, rng)
        elif f == 1: floor1_wings(L, H, z0, rng)
        else: floor2_wings(L, H, z0, rng)
        # ---- south band
        if f == 0: lobby(L, H, z0, rng)
        elif f == 2:
            for (x0, x1) in [(-7.4, -2.5), (-2.5, 2.5), (2.5, 7.4)]:
                meeting_room(L, H, x0 + 0.1, -14.7, x1 - 0.1, -8.5, z0, rng)
        else:
            for xx in (-7.2, 7.2): plant(L, xx, -14.5, z0, 0.2)
    lights = [(0, 0, 40, -1, 0)]
    for z in FLOORS:
        lights += [(x, y, z + 3.0, 0.45, 18) for x in (-18, -6, 6, 18) for y in (-8, 8)]
    targets = {0: [('lobby', 0.0, -11.0), ('ring_east', 6.2, 0.0), ('ring_west', -6.2, 0.0), ('ring_north', 0.0, 7.2), ('ring_south', 0.0, -7.2),
                   ('cafeteria', -16.0, -6.0), ('kitchen', -16.0, 10.0), ('east_corridor', 15.7, 0.0), ('east_room_n', 11.0, 3.2), ('east_room_s', 20.0, -8.0)],
               1: [('ring_east', 6.2, 3.0), ('ring_west', -6.2, 3.0), ('open_plan_a', -15.5, 0.0), ('open_plan_b', -15.5, 10.0),
                   ('narrow_corridor_s', 15.75, -9.0), ('narrow_corridor_n', 15.75, 9.0), ('cell_office_e', 20.5, 3.0), ('cell_office_w', 11.0, 3.2), ('balcony', 6.7, -11.5)],
               2: [('ring_east', 6.2, 3.0), ('ring_west', -6.2, 3.0), ('open_plan', -15.5, 0.0), ('exec_corridor', 16.0, 6.0), ('boardroom', 22.6, -7.4), ('meeting_s', 0.0, -12.0)]}
    return dict(name='astra_company', layers=layers, lights=lights, bounds=BOUNDS, spawn=SPAWNS[0], spawns=SPAWNS, targets=targets,
                floors=[('astra_company', 0.0, (-24, -15, 24, 15)), ('astra_company_floor1', FH, (-24, -15, 24, 15)), ('astra_company_floor2', 2 * FH, (-24, -15, 24, 15))])

# ------------------------------------------------------------------ ground floor
def lobby(L, H, z0, rng):
    # reception (L-shaped), seating, plants, security turnstiles near ring openings
    L.box(-4.8, -12.8, z0 + 0.55, 3.6, 0.8, 1.1, 'wood_dark', 0, True); L.box(-6.5, -12.0, z0 + 0.55, 0.8, 2.4, 1.1, 'wood_dark', 0, True)
    L.box(-4.8, -12.8, z0 + 1.12, 3.7, 0.9, 0.04, 'stainless', 0, True)
    for (x, y, yw) in [(3.5, -13.6, 0.0), (5.6, -12.0, math.pi / 2)]:
        sofa(L, x, y, yw, z0, 1.8)
    table(L, 4.6, -12.6, 0.9, 0.9, z0, 0.4, 0, 'glass', legs='four')
    for (x, y) in [(-6.9, -14.2), (6.9, -14.3), (0.0, -14.3), (6.9, -9.2)]: plant(L, x, y, z0, 0.25)
    for xx in (-5.2, -3.2, 3.2, 5.2): L.box(xx, -8.4 - 0.0, z0 + 0.5, 0.18, 1.2, 1.0, 'stainless', 0, True)   # security turnstile pillars (flank the openings)
    person(H, -4.8, -13.6, math.pi / 2 * 1.0 * -1, z0, 'stand', 'suit', 'trousers', rng=rng)  # receptionist
    person(H, 1.8, -10.2, math.pi, z0, 'stand', 'suit', 'trousers', rng=rng)
    person(H, 3.0, -9.6, -math.pi / 2, z0, 'stand', 'shirt_w', 'jeans', rng=rng)
    person(H, 5.1, -10.6, 0.5, z0, 'stand', 'shirt_g', 'jeans', rng=rng)

def ground_wings(L, H, z0, rng):
    t = 0.15
    # ---- west wing: kitchen (north) + cafeteria (south)
    wall(L, (-24, 4.0), (-7.4, 4.0), t, WH, z0, [(-15.0, 4.0), (-9.0, 1.2)], 'wall')
    L.box(-15.0, 4.0, z0 + 0.55, 4.0, 0.7, 1.1, 'stainless', 0, True)            # serving counter in the pass
    for k in range(4): L.box(-22.5 + k * 2.2, 11.0, z0 + 0.45, 1.8, 0.8, 0.9, 'stainless', 0, True)   # prep tables
    L.box(-23.2, 7.0, z0 + 0.45, 0.8, 5.0, 0.9, 'stainless', 0, True); L.box(-9.4, 13.8, z0 + 1.0, 3.5, 0.8, 2.0, 'steel', 0, True)
    for (px, py, yw) in [(-20.0, 9.2, math.pi / 2), (-15.0, 5.6, -math.pi / 2), (-12.0, 12.5, math.pi)]:
        person(H, px, py, yw, z0, 'stand', 'shirt_w', 'trousers', rng=rng)
    for r in range(4):
        for c in range(5):
            tx, ty = -21.5 + c * 3.1, -11.5 + r * 3.7
            table(L, tx, ty, 0.9, 0.9, z0, 0.74, 0, 'white', legs='four')
            for (dx, dy, yw) in [(-0.7, 0, 0), (0.7, 0, math.pi), (0, 0.7, -math.pi / 2), (0, -0.7, math.pi / 2)]:
                if rng.random() < 0.8: chair(L, tx + dx, ty + dy, yw, z0, 'fabric')
            if rng.random() < 0.35: person(H, tx - 0.7, ty, 0, z0, 'stand', rng.choice(['shirt_b', 'shirt_r', 'shirt_g']), 'jeans', rng=rng)
    L.box(-8.2, -10.0, z0 + 0.9, 0.9, 0.8, 1.8, 'red', 0, True); L.box(-8.2, -8.4, z0 + 0.9, 0.9, 0.8, 1.8, 'blue', 0, True)   # vending
    # ---- east wing: T-corridor (stub y=0, spine x=15..16.8), meeting / training / server rooms
    east_wing(L, H, z0, rng, f=0, spine=(15.0, 16.8))

def east_wing(L, H, z0, rng, f, spine):
    """T-shaped circulation: stub corridor (y = +-0.8) from the ring, then a N-S spine (x = xa..xb).
    West of the spine: 6 rooms (x 7.4..xa). East of the spine: rooms (xb..24) whose size depends on the floor."""
    t = 0.15; xa, xb = spine
    wall(L, (7.4, -0.8), (xa, -0.8), t, WH, z0); wall(L, (7.4, 0.8), (xa, 0.8), t, WH, z0)
    wr = [(-14.85, -10.2), (-10.2, -5.5), (-5.5, -0.8)]
    wrN = [(0.8, 5.5), (5.5, 10.2), (10.2, 14.85)]
    ops_w = [((a + b) / 2, 1.0) for a, b in wr + wrN]
    wall(L, (xa, -14.85), (xa, -0.8), t, WH, z0, [o for o in ops_w if o[0] < 0]); wall(L, (xa, 0.8), (xa, 14.85), t, WH, z0, [o for o in ops_w if o[0] > 0])
    for yy in (-10.2, -5.5, 5.5, 10.2): wall(L, (7.4, yy), (xa, yy), t, WH, z0)
    for (a, b) in wr + wrN:
        if f == 0: meeting_room(L, H, 7.5, a + 0.1, xa - 0.1, b - 0.1, z0, rng)
        else: office(L, H, 7.5, a, xa - 0.1, b, z0, rng, west_side=True, cy=(a + b) / 2, big=(f == 2))
    # ---- east side: spans of the 8 module rows (3.7125 m each)
    ye = [-14.85 + k * (29.7 / 8) for k in range(9)]
    if f == 0:   spans = [(0, 2, 'server'), (2, 5, 'training'), (5, 6, 'meet'), (6, 7, 'meet'), (7, 8, 'meet')]
    elif f == 2: spans = [(0, 4, 'board')] + [(k, k + 1, 'exec') for k in range(4, 8)]
    else:        spans = [(k, k + 1, 'office') for k in range(8)]
    ops_e = [((ye[a] + ye[b]) / 2, 1.0 if kind != 'board' else 2.0) for a, b, kind in spans]
    wall(L, (xb, -14.85), (xb, 14.85), t, WH, z0, ops_e)
    for a, b, kind in spans[1:]: wall(L, (xb, ye[a]), (24, ye[a]), t, WH, z0)
    for a, b, kind in spans:
        y0, y1 = ye[a], ye[b]; cy = (y0 + y1) / 2
        if kind == 'server':
            for row, ry in enumerate((y0 + 1.4, y0 + 3.4)):
                for r in range(3): L.box(19.2 + r * 1.3, ry, z0 + 1.1, 0.8, 1.1, 2.2, 'black', 0, True)
        elif kind == 'training':
            for row in range(3):
                for col in range(2):
                    table(L, 19.0 + col * 2.6, y0 + 2.0 + row * 2.6, 1.8, 0.6, z0, 0.74, 0, 'white', legs='panel')
                    chair(L, 19.0 + col * 2.6, y0 + 2.0 + row * 2.6 - 0.75, math.pi / 2, z0)
                    if rng.random() < 0.5: person(H, 19.0 + col * 2.6, y0 + 2.0 + row * 2.6 - 0.75, math.pi / 2, z0, 'sit', rng.choice(['shirt_b', 'shirt_g', 'shirt_w']), 'jeans', rng=rng)
            L.box(23.7, cy, z0 + 1.4, 0.05, 3.0, 1.6, 'white', 0, True)         # projection screen
        elif kind == 'meet':
            meeting_room(L, H, xb + 0.1, y0 + 0.1, 23.8, y1 - 0.1, z0, rng)
        elif kind == 'board':
            table(L, 20.4, cy, 4.8, 1.5, z0, 0.75, math.pi / 2, 'wood_dark', legs='panel')
            for q in range(5):
                for s in (-1, 1):
                    chair(L, 20.4 + s * 1.15, cy - 2.0 + q * 1.0, 0.0 if s < 0 else math.pi, z0, 'suit') if False else chair(L, 20.4 + s * 1.15, cy - 2.0 + q * 1.0, math.pi if s < 0 else 0.0, z0)
            for q in (0, 2, 4): person(H, 20.4 + 1.15, cy - 2.0 + q * 1.0, math.pi, z0, 'sit', 'suit', 'trousers', rng=rng)
            L.box(23.7, cy, z0 + 1.4, 0.05, 3.5, 1.6, 'white', 0, True)
        else:
            office(L, H, xb + 0.05, y0, 23.8, y1, z0, rng, west_side=False, cy=cy, big=(kind == 'exec'))

def office(L, H, x0, y0, x1, y1, z0, rng, west_side=True, cy=0.0, big=False):
    """Cell office. Desk goes on the far side from the door; occupant sits on the door side."""
    w = 1.6 if big else 1.4
    cx = x0 + 1.4 if west_side else x1 - 1.4
    desk(L, cx, cy, math.pi / 2 if west_side else -math.pi / 2, z0, w, 0.7, chair_side=-1)
    L.box(x0 + 0.4 if west_side else x1 - 0.4, y1 - 0.3, z0 + 0.9, 0.5, 0.5, 1.8, 'steel', 0, True)        # filing cabinet in the far corner
    if big:
        sofa(L, (x0 + x1) / 2 + (0.6 if west_side else -0.6), y1 - 0.7, math.pi / 2 * -1 if False else 0.0, z0, 1.4)
    if rng.random() < 0.55:
        person(H, cx + (0.60 if west_side else -0.60), cy, math.pi if west_side else 0.0, z0, 'sit',
               rng.choice(['shirt_b', 'shirt_w', 'shirt_g', 'suit']), 'trousers', rng=rng)

# ------------------------------------------------------------------ floor 1 / 2 wings
def open_plan(L, H, z0, rng, density=0.55, collab=False):
    for ci, px in enumerate((-20.0, -12.5)):
        for ri, py in enumerate((-12.5, -7.5, -2.5, 2.5, 7.5, 12.0)):
            if collab and ci == 0 and ri >= 4: continue
            for i in range(3):
                for s in (-1, 1):
                    dx = px + (i - 1) * 1.4; dy = py + s * 0.4
                    desk(L, dx, dy, 0.0 if s > 0 else math.pi, z0, 1.4, 0.7, chair_side=1, monitor=True)
                    if rng.random() < density:
                        sx, sy = (dx, dy + (0.62 if s > 0 else -0.62))
                        person(H, sx, sy, -math.pi / 2 if s > 0 else math.pi / 2, z0, 'sit', rng.choice(['shirt_b', 'shirt_w', 'shirt_g', 'shirt_r']), rng.choice(['jeans', 'trousers']), rng=rng)
    for (x, y) in [(-8.2, -14.0), (-23.4, 14.0), (-23.4, -14.0), (-8.0, 5.0)]: plant(L, x, y, z0, 0.25)
    L.box(-8.4, -4.8, z0 + 0.5, 0.7, 1.2, 1.0, 'steel', 0, True)   # copier
    L.box(-8.4, 5.0 + 1.6, z0 + 0.5, 0.5, 0.5, 1.0, 'blue', 0, True)   # water cooler

def floor1_wings(L, H, z0, rng):
    open_plan(L, H, z0, rng, 0.6)
    east_wing(L, H, z0, rng, f=1, spine=(15.0, 16.5))      # 1.35 m clear narrow spine

def floor2_wings(L, H, z0, rng):
    open_plan(L, H, z0, rng, 0.35, collab=True)
    for k in range(2): sofa(L, -21.5 + k * 3.0, 11.0, -math.pi / 2, z0, 2.0)
    table(L, -19.0, 12.8, 1.4, 1.4, z0, 0.74, 0, 'white', legs='four')
    east_wing(L, H, z0, rng, f=2, spine=(15.0, 17.0))
    # boardroom conference table in the 4 south-east rooms (merged by removing their dividers)
