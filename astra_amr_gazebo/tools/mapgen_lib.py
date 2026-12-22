"""Rasterise world geometry at robot height -> occupancy grid, reachability check, PGM/YAML export."""
import math
import numpy as np

BAND = (0.02, 0.20)   # robot body + lidar plane, metres above the floor being checked

def raster(layers, bounds, zf, res=0.05, band=BAND):
    x0, y0, x1, y1 = bounds
    W, H = int(round((x1 - x0) / res)), int(round((y1 - y0) / res))
    occ = np.zeros((H, W), bool)                       # row 0 = y0 (flipped on export)
    xs = x0 + (np.arange(W) + 0.5) * res
    ys = y0 + (np.arange(H) + 0.5) * res
    zlo, zhi = zf + band[0], zf + band[1]
    for ly in layers:
        for it in ly.items:
            if not it['collide']: continue
            cx, cy, cz = it['c']
            if it['kind'] == 'box':
                sx, sy, sz = it['s']; z_a, z_b = cz - sz / 2, cz + sz / 2
            elif it['kind'] == 'cyl':
                sz = it['h']; z_a, z_b = cz - sz / 2, cz + sz / 2
            else:
                z_a, z_b = cz - it['r'], cz + it['r']
            if z_b < zlo or z_a > zhi: continue
            if it['kind'] == 'box':
                ext = abs(sx * math.cos(it['yaw'])) / 2 + abs(sy * math.sin(it['yaw'])) / 2, \
                      abs(sx * math.sin(it['yaw'])) / 2 + abs(sy * math.cos(it['yaw'])) / 2
            else:
                ext = (it['r'], it['r'])
            i0 = max(0, int((cx - ext[0] - x0) / res) - 1); i1 = min(W, int((cx + ext[0] - x0) / res) + 2)
            j0 = max(0, int((cy - ext[1] - y0) / res) - 1); j1 = min(H, int((cy + ext[1] - y0) / res) + 2)
            if i0 >= i1 or j0 >= j1: continue
            X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1])
            dx, dy = X - cx, Y - cy
            if it['kind'] == 'box':
                c, s = math.cos(-it['yaw']), math.sin(-it['yaw'])
                lx, ly_ = dx * c - dy * s, dx * s + dy * c
                m = (abs(lx) <= sx / 2 + res * 0.25) & (abs(ly_) <= sy / 2 + res * 0.25)
            else:
                m = dx * dx + dy * dy <= (it['r'] + res * 0.25) ** 2
            occ[j0:j1, i0:i1] |= m
    return occ

def inflate(occ, radius_m, res=0.05):
    from scipy.ndimage import distance_transform_edt
    d = distance_transform_edt(~occ) * res
    return d <= radius_m, d

def reachable(blocked, start_ij, res=0.05):
    from scipy.ndimage import label
    lab, _ = label(~blocked)
    l = lab[start_ij[1], start_ij[0]]
    return (lab == l) if l > 0 else np.zeros_like(blocked)

def to_ij(x, y, bounds, res=0.05):
    return int((x - bounds[0]) / res), int((y - bounds[1]) / res)

def save_map(occ, inside_mask, bounds, path_prefix, res=0.05, name=None):
    """PGM (trinary): 0 occupied, 254 free, 205 unknown."""
    from PIL import Image
    img = np.full(occ.shape, 205, np.uint8)
    img[inside_mask] = 254
    img[occ] = 0
    img = np.flipud(img)
    Image.fromarray(img, 'L').save(path_prefix + '.pgm')
    base = path_prefix.split('/')[-1]
    open(path_prefix + '.yaml', 'w').write(
        f"image: {base}.pgm\nmode: trinary\nresolution: {res}\n"
        f"origin: [{bounds[0]}, {bounds[1]}, 0.0]\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.25\n")

def min_passage_width(free_infl_dist, reach, res=0.05):
    """Rough narrowest passage: smallest 'ridge' clearance along skeleton-like maxima (2*dist)."""
    return None
