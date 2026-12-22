#!/usr/bin/env python3
"""Regenerate Gazebo worlds and their matching maps in the sibling astra_amr_navigation package.

Usage (from the repository root):   python3 astra_amr_gazebo/tools/generate_worlds.py
Only needs numpy, scipy, Pillow. Deterministic (fixed random seeds)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
PACKAGE_ROOT = os.path.dirname(HERE)
REPO_ROOT = os.path.dirname(PACKAGE_ROOT)
WORLD_DIR = os.path.join(PACKAGE_ROOT, 'worlds')
MAP_DIR = os.path.join(REPO_ROOT, 'astra_amr_navigation', 'maps')
import numpy as np
import worldgen_lib as wl, mapgen_lib as mg
import build_factory, build_company

RES = 0.05
ROBOT_CHECK_RADIUS = 0.30      # circumscribed radius of the Astra footprint is ~0.33 m

def write_world(w):
    path = os.path.join(WORLD_DIR, w['name'] + '.sdf')
    open(path, 'w', encoding='utf-8').write(wl.world_sdf(w['name'], w['layers'], w['lights']))
    print('wrote', path, f"({os.path.getsize(path)/1024:.0f} kB, {sum(len(l.items) for l in w['layers'])} primitives)")

def write_maps(w):
    os.makedirs(MAP_DIR, exist_ok=True)
    b = w['bounds']
    for name, zf, (ix0, iy0, ix1, iy1) in w['floors']:
        occ = mg.raster(w['layers'], b, zf, RES)
        xs = b[0] + (np.arange(occ.shape[1]) + .5) * RES; ys = b[1] + (np.arange(occ.shape[0]) + .5) * RES
        inside = (xs[None, :] > ix0) & (xs[None, :] < ix1) & (ys[:, None] > iy0) & (ys[:, None] < iy1)
        mg.save_map(occ, inside, b, os.path.join(MAP_DIR, name), RES)
        print('  map', name)

def check(w):
    b = w['bounds']; ok = True
    floors = w['floors']
    for k, (name, zf, _) in enumerate(floors):
        occ = mg.raster(w['layers'], b, zf, RES); blocked, d = mg.inflate(occ, ROBOT_CHECK_RADIUS, RES)
        sp = w.get('spawns', {0: w['spawn']})[k]; i, j = mg.to_ij(sp[0], sp[1], b, RES)
        reach = mg.reachable(blocked, (i, j), RES)
        tg = w['targets'][k] if isinstance(w['targets'], dict) else w['targets']
        bad = [t[0] for t in tg if not reach[mg.to_ij(t[1], t[2], b, RES)[::-1]]]
        print(f"  {name}: spawn free={not blocked[j, i]}, reachable area={reach.sum()*RES*RES:.0f} m2, unreachable targets={bad or 'none'}")
        ok &= (not blocked[j, i]) and not bad
    return ok

if __name__ == '__main__':
    good = True
    for mod in (build_factory, build_company):
        w = mod.build(); write_world(w); write_maps(w); good &= check(w)
    sys.exit(0 if good else 1)
