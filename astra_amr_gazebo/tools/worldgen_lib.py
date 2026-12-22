"""Small helper library that writes Gazebo Fortress (SDF 1.8) worlds for Astra AMR.

Everything is a static primitive (box / cylinder / sphere). Each primitive can
carry a collision and a visual. NOTE: gpu_lidar "sees" VISUAL geometry, physics
uses COLLISION geometry, so anything near the robot must have both.
"""
import math, random
from xml.sax.saxutils import escape

PALETTE = {
    'concrete': (0.55, 0.55, 0.56), 'floor_ind': (0.42, 0.43, 0.45), 'floor_off': (0.72, 0.70, 0.66),
    'floor_tile': (0.80, 0.80, 0.78), 'carpet': (0.30, 0.34, 0.42), 'wall': (0.88, 0.88, 0.86),
    'wall_dark': (0.45, 0.47, 0.50), 'cladding': (0.62, 0.66, 0.70), 'glass': (0.55, 0.75, 0.90),
    'steel': (0.50, 0.52, 0.55), 'steel_dark': (0.25, 0.27, 0.30), 'yellow': (0.95, 0.78, 0.10),
    'orange': (0.95, 0.45, 0.08), 'red': (0.75, 0.12, 0.10), 'blue': (0.12, 0.30, 0.65),
    'green': (0.15, 0.55, 0.25), 'wood': (0.62, 0.45, 0.28), 'wood_dark': (0.38, 0.25, 0.15),
    'cardboard': (0.70, 0.55, 0.35), 'white': (0.93, 0.93, 0.93), 'black': (0.08, 0.08, 0.09),
    'belt': (0.12, 0.12, 0.14), 'rubber': (0.15, 0.15, 0.15), 'plant': (0.15, 0.45, 0.18),
    'skin': (0.86, 0.68, 0.55), 'skin2': (0.55, 0.38, 0.28), 'skin3': (0.72, 0.52, 0.40),
    'jeans': (0.18, 0.24, 0.40), 'trousers': (0.20, 0.20, 0.23), 'shirt_w': (0.90, 0.90, 0.92),
    'shirt_b': (0.30, 0.50, 0.78), 'shirt_g': (0.40, 0.65, 0.45), 'shirt_r': (0.75, 0.35, 0.35),
    'suit': (0.14, 0.15, 0.20), 'hivis': (0.95, 0.55, 0.10), 'hardhat': (0.95, 0.85, 0.15),
    'fabric': (0.50, 0.25, 0.28), 'fabric2': (0.25, 0.38, 0.45), 'stainless': (0.75, 0.77, 0.80),
    'tile_wc': (0.85, 0.90, 0.92), 'pallet': (0.72, 0.58, 0.38), 'rack_blue': (0.10, 0.28, 0.60),
    'rack_orange': (0.92, 0.42, 0.08), 'asphalt': (0.20, 0.20, 0.21), 'truck': (0.88, 0.88, 0.90),
    'safety_green': (0.10, 0.62, 0.30),
}
SKINS = ['skin', 'skin2', 'skin3']

def rot(dx, dy, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return dx * c - dy * s, dx * s + dy * c

class Layer:
    """One SDF <link>. Also keeps a geometry list for map generation / validation."""
    def __init__(self, name):
        self.name = name
        self.items = []     # dicts

    def _add(self, kind, **kw):
        kw['kind'] = kind
        self.items.append(kw)

    def box(self, cx, cy, cz, sx, sy, sz, color='concrete', yaw=0.0, collide=True, alpha=1.0, visual=True):
        self._add('box', c=(cx, cy, cz), s=(sx, sy, sz), color=color, yaw=yaw, collide=collide, alpha=alpha, visual=visual)

    def cyl(self, cx, cy, cz, r, h, color='steel', collide=True, alpha=1.0):
        self._add('cyl', c=(cx, cy, cz), r=r, h=h, color=color, yaw=0.0, collide=collide, alpha=alpha, visual=True)

    def sph(self, cx, cy, cz, r, color='skin', collide=True):
        self._add('sph', c=(cx, cy, cz), r=r, color=color, yaw=0.0, collide=collide, alpha=1.0, visual=True)

    # ---- compound helpers (local offsets rotated by yaw) ----
    def lbox(self, ox, oy, yaw, dx, dy, z, sx, sy, sz, color, collide=True, alpha=1.0):
        rx, ry = rot(dx, dy, yaw)
        self.box(ox + rx, oy + ry, z, sx, sy, sz, color, yaw, collide, alpha)

    def lcyl(self, ox, oy, yaw, dx, dy, z, r, h, color, collide=True):
        rx, ry = rot(dx, dy, yaw)
        self.cyl(ox + rx, oy + ry, z, r, h, color, collide)

    # ---- SDF ----
    def sdf(self, indent='      '):
        out = []
        for i, it in enumerate(self.items):
            k = it['kind']
            cx, cy, cz = it['c']
            pose = f"{cx:.3f} {cy:.3f} {cz:.3f} 0 0 {it['yaw']:.4f}"
            if k == 'box':
                geom = f"<box><size>{it['s'][0]:.3f} {it['s'][1]:.3f} {it['s'][2]:.3f}</size></box>"
            elif k == 'cyl':
                geom = f"<cylinder><radius>{it['r']:.3f}</radius><length>{it['h']:.3f}</length></cylinder>"
            else:
                geom = f"<sphere><radius>{it['r']:.3f}</radius></sphere>"
            r, g, b = PALETTE[it['color']]
            a = it['alpha']
            if it['collide']:
                out.append(f'<collision name="c{i}"><pose>{pose}</pose><geometry>{geom}</geometry></collision>')
            if it['visual']:
                out.append(
                    f'<visual name="v{i}"><pose>{pose}</pose><geometry>{geom}</geometry>'
                    f'<material><ambient>{r*0.7:.2f} {g*0.7:.2f} {b*0.7:.2f} {a}</ambient>'
                    f'<diffuse>{r:.2f} {g:.2f} {b:.2f} {a}</diffuse><specular>0.05 0.05 0.05 1</specular></material>'
                    + ('<transparency>%.2f</transparency>' % (1 - a) if a < 1 else '') + '</visual>')
        return ('\n' + indent).join(out)

# ---------------------------------------------------------------- structure
def wall(ly, p1, p2, t, h, z0, openings=(), color='wall', head=2.1, ext=True, collide=True):
    """Axis-aligned wall from p1 to p2. openings = [(centre_along_wall, width), ...]."""
    (x1, y1), (x2, y2) = p1, p2
    horiz = abs(y1 - y2) < 1e-9
    a, b = (min(x1, x2), max(x1, x2)) if horiz else (min(y1, y2), max(y1, y2))
    if ext:
        a -= t / 2; b += t / 2
    fixed = y1 if horiz else x1
    ops = sorted([(c - w / 2, c + w / 2) for c, w in openings])
    segs, cur = [], a
    for lo, hi in ops:
        if lo > cur + 1e-6: segs.append((cur, lo))
        cur = max(cur, hi)
    if cur < b - 1e-6: segs.append((cur, b))
    def put(lo, hi, zlo, zhi, col=color, al=1.0):
        if hi - lo < 1e-4 or zhi - zlo < 1e-4: return
        m, L, zc, H = (lo + hi) / 2, hi - lo, z0 + (zlo + zhi) / 2, zhi - zlo
        if horiz: ly.box(m, fixed, zc, L, t, H, col, 0, collide, al)
        else: ly.box(fixed, m, zc, t, L, H, col, 0, collide, al)
    for lo, hi in segs: put(lo, hi, 0, h)
    if head < h:
        for c, w in openings: put(c - w / 2, c + w / 2, head, h)

def glass_wall(ly, p1, p2, t, h, z0, openings=(), sill=0.9, top=2.7, mullion=1.5, base_color='wall', head=2.1):
    """Wall with a solid base, glass band and solid top (office facade / partitions)."""
    (x1, y1), (x2, y2) = p1, p2
    horiz = abs(y1 - y2) < 1e-9
    a, b = (min(x1, x2), max(x1, x2)) if horiz else (min(y1, y2), max(y1, y2))
    fixed = y1 if horiz else x1
    # solid base
    wall(ly, p1, p2, t, sill, z0, openings, base_color, head=99)
    # glass band (visual+collision so lidar and physics agree)
    segs = []
    ops = sorted([(c - w / 2, c + w / 2) for c, w in openings]); cur = a - t / 2
    for lo, hi in ops:
        if lo > cur: segs.append((cur, lo))
        cur = hi
    segs.append((cur, b + t / 2))
    for lo, hi in segs:
        if hi - lo < 1e-3: continue
        m, L, zc, H = (lo + hi) / 2, hi - lo, z0 + (sill + top) / 2, top - sill
        if horiz: ly.box(m, fixed, zc, L, t * 0.5, H, 'glass', 0, True, 0.35)
        else: ly.box(fixed, m, zc, t * 0.5, L, H, 'glass', 0, True, 0.35)
        n = int(L // mullion)
        for k in range(n + 1):
            pos = lo + k * L / max(n, 1)
            if horiz: ly.box(pos, fixed, zc, 0.06, t, H, 'steel_dark', 0, True)
            else: ly.box(fixed, pos, zc, t, 0.06, H, 'steel_dark', 0, True)
    # top band
    if top < h:
        for lo, hi in segs:
            m, L = (lo + hi) / 2, hi - lo
            zc, H = z0 + (top + h) / 2, h - top
            if horiz: ly.box(m, fixed, zc, L, t, H, base_color, 0, True)
            else: ly.box(fixed, m, zc, t, L, H, base_color, 0, True)

def rect_walls(ly, x0, y0, x1, y1, t, h, z0, doors=None, color='wall', head=2.1):
    """4 walls of a rectangle. doors = {'N':[(c,w)], 'S':..., 'E':..., 'W':...}."""
    d = doors or {}
    wall(ly, (x0, y1), (x1, y1), t, h, z0, d.get('N', ()), color, head)
    wall(ly, (x0, y0), (x1, y0), t, h, z0, d.get('S', ()), color, head)
    wall(ly, (x1, y0), (x1, y1), t, h, z0, d.get('E', ()), color, head)
    wall(ly, (x0, y0), (x0, y1), t, h, z0, d.get('W', ()), color, head)

def slab_with_holes(ly, x0, y0, x1, y1, ztop, thick, holes, color='concrete'):
    """Floor slab (top at ztop) with rectangular holes [(hx0,hy0,hx1,hy1)]. Splits into strips."""
    xs = sorted(set([x0, x1] + [v for h in holes for v in (h[0], h[2])]))
    ys = sorted(set([y0, y1] + [v for h in holes for v in (h[1], h[3])]))
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any(h[0] <= cx <= h[2] and h[1] <= cy <= h[3] for h in holes): continue
            ly.box(cx, cy, ztop - thick / 2, xs[i + 1] - xs[i], ys[j + 1] - ys[j], thick, color, 0, True)

# ---------------------------------------------------------------- people
def person(ly, x, y, yaw, z0=0.0, pose='stand', shirt='shirt_b', pants='trousers', hat=False, vest=False, skin=None, rng=random):
    """Primitive-built human, ~1.75 m. Local +x is the facing direction. pose: 'stand' | 'sit'."""
    skin = skin or rng.choice(SKINS)
    if pose == 'stand':
        for s in (-1, 1): ly.lcyl(x, y, yaw, 0.0, s * 0.10, z0 + 0.43, 0.075, 0.86, pants)
        zt = z0 + 0.86 + 0.29
        ly.lbox(x, y, yaw, 0, 0, zt, 0.24, 0.42, 0.58, 'hivis' if vest else shirt)
        for s in (-1, 1): ly.lbox(x, y, yaw, 0.02, s * 0.255, zt - 0.03, 0.09, 0.09, 0.54, shirt)
        hx, hy, zh = x, y, z0 + 1.45 + 0.12
    else:   # seated: thighs forward, shins down, torso upright, hips at (x, y)
        for s in (-1, 1):
            ly.lbox(x, y, yaw, 0.21, s * 0.10, z0 + 0.52, 0.42, 0.14, 0.12, pants)
            ly.lcyl(x, y, yaw, 0.40, s * 0.10, z0 + 0.26, 0.065, 0.52, pants)
        zt = z0 + 0.58 + 0.29
        ly.lbox(x, y, yaw, 0.0, 0, zt, 0.24, 0.42, 0.58, shirt)
        for s in (-1, 1): ly.lbox(x, y, yaw, 0.18, s * 0.255, zt - 0.10, 0.34, 0.08, 0.08, shirt)
        hx, hy, zh = x, y, z0 + 0.58 + 0.58 + 0.12
    ly.sph(hx, hy, zh, 0.11, skin)
    if hat: ly.cyl(hx, hy, zh + 0.08, 0.125, 0.07, 'hardhat')

# ---------------------------------------------------------------- furniture
def chair(ly, x, y, yaw, z0=0.0, color='fabric2'):
    ly.cyl(x, y, z0 + 0.05, 0.26, 0.08, 'black')                    # 5-star base footprint
    ly.cyl(x, y, z0 + 0.27, 0.03, 0.40, 'steel_dark')
    ly.lbox(x, y, yaw, 0, 0, z0 + 0.48, 0.46, 0.46, 0.07, color)
    ly.lbox(x, y, yaw, -0.22, 0, z0 + 0.78, 0.06, 0.44, 0.50, color)

def desk(ly, x, y, yaw, z0=0.0, w=1.4, d=0.7, chair_side=-1, with_chair=True, monitor=True):
    ly.lbox(x, y, yaw, 0, 0, z0 + 0.73, w, d, 0.04, 'wood')
    for s in (-1, 1): ly.lbox(x, y, yaw, s * (w / 2 - 0.02), 0, z0 + 0.35, 0.04, d - 0.06, 0.70, 'white')
    ly.lbox(x, y, yaw, 0, -chair_side * (d / 2 - 0.03), z0 + 0.40, w - 0.1, 0.02, 0.60, 'white')
    if monitor:
        ly.lbox(x, y, yaw, 0, -chair_side * 0.15, z0 + 0.98, 0.55, 0.04, 0.32, 'black')
    if with_chair:
        cx, cy = rot(0, chair_side * (d / 2 + 0.30), yaw)
        chair(ly, x + cx, y + cy, yaw + (math.pi / 2 if chair_side > 0 else -math.pi / 2) * -1, z0)

def table(ly, x, y, w, d, z0=0.0, h=0.74, yaw=0.0, color='wood', legs='panel'):
    ly.lbox(x, y, yaw, 0, 0, z0 + h, w, d, 0.05, color)
    if legs == 'panel':
        for s in (-1, 1): ly.lbox(x, y, yaw, s * (w / 2 - 0.1), 0, z0 + h / 2, 0.05, d * 0.7, h, 'steel_dark')
    else:
        for sx in (-1, 1):
            for sy in (-1, 1): ly.lbox(x, y, yaw, sx * (w / 2 - 0.08), sy * (d / 2 - 0.08), z0 + h / 2, 0.06, 0.06, h, 'steel_dark')

def plant(ly, x, y, z0=0.0, r=0.25):
    ly.cyl(x, y, z0 + 0.25, r, 0.5, 'concrete')
    ly.cyl(x, y, z0 + 0.95, r * 1.2, 0.8, 'plant', collide=False)

def cabinet(ly, x, y, w, d, h, z0=0.0, yaw=0.0, color='steel'):
    ly.box(x, y, z0 + h / 2, w, d, h, color, yaw, True)

def sofa(ly, x, y, yaw, z0=0.0, w=1.8, color='fabric'):
    ly.lbox(x, y, yaw, 0, 0, z0 + 0.22, w, 0.85, 0.44, color)
    ly.lbox(x, y, yaw, -0.36, 0, z0 + 0.60, 0.14, w, 0.40, color)

# ---------------------------------------------------------------- SDF world writer
def world_sdf(name, layers, lights, ground=(140, 100), extra_models=''):
    L = []
    L.append(f'''<?xml version="1.0" encoding="utf-8"?>
<sdf version="1.8">
  <world name="{name}">
    <gravity>0 0 -9.8</gravity>
    <physics name="default_physics" type="ignored">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
      <real_time_update_rate>1000</real_time_update_rate>
    </physics>
    <plugin name="ignition::gazebo::systems::Physics" filename="ignition-gazebo-physics-system" />
    <plugin name="ignition::gazebo::systems::UserCommands" filename="ignition-gazebo-user-commands-system" />
    <plugin name="ignition::gazebo::systems::SceneBroadcaster" filename="ignition-gazebo-scene-broadcaster-system" />
    <plugin name="ignition::gazebo::systems::Sensors" filename="libignition-gazebo-sensors-system.so">
      <render_engine>ogre2</render_engine>
    </plugin>
    <plugin name="ignition::gazebo::systems::Imu" filename="libignition-gazebo-imu-system.so" />
    <magnetic_field>6e-06 2.3e-05 -4.2e-05</magnetic_field>
    <atmosphere type="adiabatic" />
    <scene>
      <ambient>0.55 0.55 0.58 1</ambient>
      <background>0.78 0.82 0.88 1</background>
      <shadows>true</shadows>
    </scene>
    <model name="ground">
      <static>true</static>
      <pose>0 0 -0.05 0 0 0</pose>
      <link name="ground_link">
        <collision name="ground_collision">
          <geometry><box><size>{ground[0]} {ground[1]} 0.1</size></box></geometry>
          <surface><friction><ode><mu>1.0</mu><mu2>1.0</mu2></ode></friction></surface>
        </collision>
        <visual name="ground_visual">
          <geometry><box><size>{ground[0]} {ground[1]} 0.1</size></box></geometry>
          <material><ambient>0.30 0.31 0.32 1</ambient><diffuse>0.38 0.39 0.40 1</diffuse><specular>0.05 0.05 0.05 1</specular></material>
        </visual>
      </link>
    </model>''')
    for ly in layers:
        L.append(f'''    <model name="{ly.name}">
      <static>true</static>
      <link name="{ly.name}_link">
      {ly.sdf()}
      </link>
    </model>''')
    L.append(extra_models)
    for i, (x, y, z, inten, rng_) in enumerate(lights):
        if i == 0 and inten < 0:
            L.append(f'''    <light name="sun" type="directional">
      <pose>0 0 30 0 0 0</pose><cast_shadows>true</cast_shadows><intensity>0.9</intensity>
      <direction>-0.4 0.2 -0.9</direction><diffuse>0.75 0.75 0.75 1</diffuse><specular>0.15 0.15 0.15 1</specular>
    </light>''')
            continue
        L.append(f'''    <light name="lamp_{i}" type="point">
      <pose>{x} {y} {z} 0 0 0</pose><cast_shadows>false</cast_shadows><intensity>{inten}</intensity>
      <diffuse>0.95 0.93 0.88 1</diffuse><specular>0.1 0.1 0.1 1</specular>
      <attenuation><range>{rng_}</range><linear>0.05</linear><constant>0.7</constant><quadratic>0.002</quadratic></attenuation>
    </light>''')
    L.append('  </world>\n</sdf>\n')
    return '\n'.join(L)
