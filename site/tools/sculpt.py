"""Sculpt the plastic players. Each is one solid built from rounded limbs melted together, like a moulded toy, then thinned for the web.

Run: python tools/sculpt.py OUT_FOLDER   (needs numpy, scikit-image, fast-simplification)
Metres, facing +x, z up. Written as: vertex count, triangle count, positions (int16), normals (int8), trousers above zero (int8), indices (uint16).
"""
from __future__ import annotations

import sys
from pathlib import Path

import fast_simplification
import numpy as np
from skimage.measure import marching_cubes

STEP, TRIANGLES, UNIT = .0125, 8000, 1 / 12000
A = np.array


def limb(p, a, b, ra, rb):
    a, b = A(a, float), A(b, float)
    pa, ba = p - a, b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
    return np.linalg.norm(pa - h[..., None] * ba, axis=-1) - (ra + (rb - ra) * h)


def egg(p, c, r):
    r = A(r, float); q = (p - A(c, float)) / r
    k = np.linalg.norm(q, axis=-1)
    return (k - 1) * r.min()


def melt(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def turn(p, c, tilt):
    """Rotate about y so a head can look up or down."""
    q = p - A(c, float); s, k = np.sin(tilt), np.cos(tilt)
    return np.stack([q[..., 0] * k + q[..., 2] * s, q[..., 1], -q[..., 0] * s + q[..., 2] * k], -1)


def head(p, c, tilt):
    q = turn(p, c, tilt)
    shell = egg(q, (0, 0, 0), (.172, .143, .158))
    shell = melt(shell, limb(q, (-.02, -.118, -.085), (-.02, .118, -.085), .052, .052), .03)
    shell = np.maximum(shell, -egg(q, (.165, 0, -.048), (.125, .098, .082)))
    ridge = limb(q, (-.13, 0, .098), (.105, 0, .125), .016, .016)
    out = np.minimum(melt(shell, ridge, .012), egg(q, (.045, 0, -.045), (.088, .082, .105)))
    for z, reach in ((-.045, .218), (-.092, .212), (-.135, .19)):
        for s in (1, -1):
            out = np.minimum(out, limb(q, (.075, s * .122, z), (reach - .03, s * .072, z), .0135, .0135))
            out = np.minimum(out, limb(q, (reach - .03, s * .072, z), (reach, 0, z), .0135, .0135))
    return np.minimum(out, limb(q, (.216, 0, -.04), (.19, 0, -.138), .0135, .0135))


def along(a, b, t):
    return A(a, float) + (A(b, float) - A(a, float)) * t


def player(p, j, bulk=1.0, tilt=0.0, base=(0, 0, .5, .36), cloth=False):
    """Pants, then a jersey over them, then pads and sleeves: hard edges where cloth ends, soft ones where the body bends."""
    b = bulk; j = {k: A(v, float) for k, v in j.items()}
    out = limb(p, j["pelvis"] + (0, -.07, 0), j["pelvis"] + (0, .07, 0), .162 * b, .162 * b); below = None
    for s in "lr":
        shin = melt(limb(p, j["k" + s], j["a" + s], .086 * b, .062), egg(p, along(j["k" + s], j["a" + s], .38), (.098 * b, .092 * b, .13)), .05)
        shoe = melt(limb(p, j["a" + s], j["t" + s], .07, .062), limb(p, j["a" + s] + (-.045, 0, -.025), j["a" + s], .058, .062), .03)
        pants = melt(limb(p, j["h" + s], along(j["h" + s], j["k" + s], .98), .15 * b, .114 * b), egg(p, j["k" + s] + (.012, 0, 0), (.115 * b, .108 * b, .115 * b)), .04)
        out = melt(out, pants, .07); leg = melt(shin, shoe, .02); below = leg if below is None else np.minimum(below, leg)
    trousers = out; out = melt(out, below, .008)
    hem = along(j["pelvis"], j["chest"], .16)
    jersey = melt(limb(p, hem, along(j["pelvis"], j["chest"], .92), .202 * b, .214 * b), limb(p, j["chest"] + (0, -.08, 0), j["chest"] + (0, .08, 0), .20 * b, .20 * b), .06)
    pads = limb(p, j["sl"] + (0, .012, .04), j["sr"] + (0, -.012, .04), .148 * b, .148 * b)
    jersey = melt(jersey, pads, .06)
    jersey = melt(jersey, limb(p, j["chest"], j["neck"], .15, .105), .06)
    out = melt(out, jersey, .006); rest = np.minimum(below, jersey)
    for s in "lr":
        side = 1 if s == "l" else -1
        cap = egg(p, j["s" + s] + (0, side * .045, .045), (.155 * b, .125 * b, .118 * b))
        sleeve = limb(p, j["s" + s], along(j["s" + s], j["e" + s], .62), .128 * b, .116 * b)
        arm = melt(limb(p, j["s" + s], j["e" + s], .10 * b, .078 * b), limb(p, j["e" + s], j["w" + s], .078 * b, .056 * b), .02)
        fist = melt(egg(p, j["w" + s], (.082, .068, .08)), limb(p, j["w" + s], along(j["e" + s], j["w" + s], .78), .066, .062), .012)
        whole = melt(melt(arm, fist, .006), melt(sleeve, cap, .03), .006); out = np.minimum(out, whole); rest = np.minimum(rest, whole)
    out = melt(out, limb(p, j["neck"], j["head"], .085, .085), .02)
    out = np.minimum(out, head(A(j["head"] + (.01, 0, .035)) + (p - A(j["head"] + (.01, 0, .035))) / 1.2, j["head"] + (.01, 0, .035), tilt) * 1.2)
    x, y, rx, ry = base
    q = np.stack([(p[..., 0] - x) / rx, (p[..., 1] - y) / ry], -1)
    flat = (np.linalg.norm(q, axis=-1) - 1) * min(rx, ry)
    d = np.stack([flat + .02, np.abs(p[..., 2] - .005) - .018], -1)
    disc = np.minimum(d.max(-1), 0) + np.linalg.norm(np.maximum(d, 0), axis=-1) - .014
    if cloth:
        return np.minimum(rest, disc) - trousers
    return melt(out, disc, .015)


STANCE = dict(pelvis=(-.40, 0, .88), chest=(.06, 0, .84), neck=(.21, 0, .90), head=(.33, 0, .985), sl=(.08, .235, .86), sr=(.08, -.235, .84),
              el=(-.17, .37, .70), wl=(.02, .33, .47), er=(.20, -.27, .47), wr=(.31, -.21, .10), hl=(-.41, .12, .84), hr=(-.41, -.12, .84),
              kl=(-.08, .19, .52), al=(-.27, .19, .13), tl=(-.09, .20, .065), kr=(-.23, -.18, .41), ar=(-.63, -.18, .20), tr=(-.50, -.18, .075))
BURST = dict(pelvis=(-.13, 0, .92), chest=(.27, 0, 1.26), neck=(.40, 0, 1.38), head=(.51, 0, 1.50), sl=(.28, .235, 1.30), sr=(.28, -.235, 1.30),
             el=(-.05, .39, 1.17), wl=(-.17, .33, .90), er=(.55, -.34, 1.10), wr=(.74, -.22, 1.31), hl=(-.13, .11, .90), hr=(-.13, -.11, .90),
             kl=(.32, .14, .83), al=(.12, .14, .45), tl=(.30, .14, .37), kr=(-.46, -.13, .55), ar=(-.80, -.13, .24), tr=(-.70, -.13, .085))
BLOCK = dict(pelvis=(-.26, 0, .76), chest=(.05, 0, 1.10), neck=(.13, 0, 1.24), head=(.21, 0, 1.36), sl=(.05, .29, 1.15), sr=(.05, -.29, 1.15),
             el=(.24, .39, .92), wl=(.49, .20, 1.08), er=(.24, -.39, .92), wr=(.49, -.20, 1.08), hl=(-.26, .15, .74), hr=(-.26, -.15, .74),
             kl=(.13, .28, .52), al=(-.11, .31, .13), tl=(.09, .34, .065), kr=(.13, -.28, .52), ar=(-.11, -.31, .13), tr=(.09, -.34, .065))
PASSER = dict(pelvis=(-.06, 0, .95), chest=(.03, 0, 1.34), neck=(.08, 0, 1.50), head=(.12, 0, 1.64), sl=(.03, .235, 1.40), sr=(.03, -.235, 1.40),
              el=(.12, .30, 1.13), wl=(.36, .10, 1.17), er=(.12, -.30, 1.13), wr=(.36, -.10, 1.17), hl=(-.06, .12, .92), hr=(-.06, -.12, .92),
              kl=(.08, .18, .53), al=(-.06, .20, .13), tl=(.13, .22, .065), kr=(.08, -.18, .53), ar=(-.06, -.20, .13), tr=(.13, -.22, .065))
BACK = dict(pelvis=(-.24, 0, .87), chest=(.10, 0, 1.13), neck=(.21, 0, 1.25), head=(.31, 0, 1.36), sl=(.11, .235, 1.17), sr=(.11, -.235, 1.17),
            el=(.12, .36, .89), wl=(.16, .24, .64), er=(.12, -.36, .89), wr=(.16, -.24, .64), hl=(-.24, .12, .84), hr=(-.24, -.12, .84),
            kl=(.08, .20, .53), al=(-.12, .21, .13), tl=(.07, .23, .065), kr=(.08, -.20, .53), ar=(-.12, -.21, .13), tr=(.07, -.23, .065))
POSES = {"stance": (STANCE, 1.0, -.10, (-.18, 0, .52, .31)), "burst": (BURST, 1.0, .06, (-.24, 0, .56, .31)), "block": (BLOCK, 1.14, .02, (0, 0, .36, .44)),
         "passer": (PASSER, .92, 0., (.03, 0, .32, .34)), "back": (BACK, .97, 0., (-.02, 0, .34, .36))}


def sculpt(name: str, out: Path) -> None:
    j, bulk, tilt, base = POSES[name]
    pts = A(list(j.values())); lo, hi = np.minimum(pts.min(0) - .33, (base[0] - base[2] - .05, -base[3] - .05, -.05)), np.maximum(pts.max(0) + .33, (base[0] + base[2] + .05, base[3] + .05, 0))
    lo[2] = -.05
    axes = [np.arange(a, b, STEP) for a, b in zip(lo, hi)]
    field = np.empty([len(a) for a in axes], np.float32)
    yz = np.stack(np.meshgrid(axes[1], axes[2], indexing="ij"), -1)
    for i in range(0, len(axes[0]), 16):
        xs = axes[0][i:i + 16]
        p = np.concatenate([np.broadcast_to(xs[:, None, None, None], (len(xs), *yz.shape[:2], 1)), np.broadcast_to(yz, (len(xs), *yz.shape))], -1)
        field[i:i + 16] = player(p, j, bulk, tilt, base)
    v, f, _, _ = marching_cubes(field, 0, spacing=(STEP,) * 3)
    v = v.astype(np.float32) + lo.astype(np.float32)
    v, f = fast_simplification.simplify(v, f.astype(np.int32), target_count=TRIANGLES, agg=4)
    e = 2e-3; near = lambda d: player(v + d, j, bulk, tilt, base)
    n = np.stack([near(A(d) * e) - near(-A(d) * e) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], -1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    cloth = np.round(np.clip(player(v, j, bulk, tilt, base, cloth=True) / .05, -1, 1) * 127)
    face = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if (np.einsum("ij,ij->i", face, n[f[:, 0]]) > 0).mean() < .5:
        f = f[:, ::-1]
    with open(out / f"{name}.bin", "wb") as h:
        A([len(v), len(f)], np.uint32).tofile(h)
        np.round(v / UNIT).astype(np.int16).tofile(h); np.round(n * 127).astype(np.int8).tofile(h); cloth.astype(np.int8).tofile(h)
        h.write(b"\0" * ((-(len(v) * 10)) % 4))
        f.astype(np.uint16).tofile(h)
    print(name, len(v), "points", len(f), "triangles", (out / f"{name}.bin").stat().st_size // 1024, "KB", v.min(0).round(2), v.max(0).round(2))


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:] or POSES:
        sculpt(name, out)
