"""Compare upstream print/head.stl (b23317a) with the sim head.stl in the robot.xml head_assembly
frame, fit the eye rims, profile the bores, and measure the bezels (Woz 2026-11-24). Read-only.
Usage: python3 printfit2.py <sim_robot_dir> <print_dir> [<playground_head_stl>]"""

import sys
import xml.etree.ElementTree as ET
import numpy as np
import trimesh
from scipy.spatial import cKDTree

SIM, PR = sys.argv[1:3]
PG = sys.argv[3] if len(sys.argv) > 3 else None
root = ET.parse(f"{SIM}/robot.xml").getroot()
files = {m.get("name"): m.get("file") for m in root.iter("mesh")}


def f(s, d):
    return np.array([float(x) for x in (s or d).split()])


def R(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
            [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
            [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)],
        ]
    )


ha = next(b for b in root.iter("body") if b.get("name") == "head_assembly")
g = next(g for g in ha.findall("geom") if g.get("mesh") == "head")
T = np.eye(4)
T[:3, :3] = R(f(g.get("quat"), "1 0 0 0"))
T[:3, 3] = f(g.get("pos"), "0 0 0") * 1000
print("head geom transform (print mm -> ha mm): rot", T[:3, :3].round(4).tolist(), "trans", T[:3, 3].round(3).tolist())


def to_ha(path, metres):
    t = trimesh.load(path, force="mesh")
    if metres:
        t.apply_scale(1000)
    t.apply_transform(T)
    return t


sim = to_ha(f"{SIM}/{files['head']}", True)
prt = to_ha(f"{PR}/head.stl", False)


def stats(n, t):
    print(
        f"{n}: vol {t.volume / 1000:.3f} cm3 area {t.area:.0f} mm2 watertight {t.is_watertight} "
        f"bounds {t.bounds.round(2).tolist()}"
    )


def fit(P):
    A = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]
    cx, cy, c = np.linalg.lstsq(A, (P**2).sum(1), rcond=None)[0]
    r = np.sqrt(c + cx * cx + cy * cy)
    d = np.hypot(P[:, 0] - cx, P[:, 1] - cy)
    return cx, cy, r, d.min(), d.max(), np.sqrt(((d - r) ** 2).mean())


def rims(n, t):
    for z in (-58.8, -58.0, -57.3, -56.5):
        s = t.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if s is None:
            print(f"  {n} z {z}: no section")
            continue
        for ey in (40.0, -40.0):
            for ent in s.entities:
                P = s.vertices[ent.points][:, :2]
                if len(P) < 8 or np.hypot(*(P.mean(0) - [10.34, ey])) > 3:
                    continue
                cx, cy, r, a, b, rms = fit(P)
                if 5 < r < 20:
                    print(
                        f"  {n} z {z:6.1f} y{ey:+.0f}: centre ({cx:6.2f},{cy:6.2f}) D {2 * r:5.2f} "
                        f"rmin {a:5.2f} rmax {b:5.2f} rms {rms:.3f}"
                    )


def diff(n, t):
    A = sim.sample(80000, seed=4)
    B = t.sample(80000, seed=3)
    dA = cKDTree(B).query(A)[0]
    dB = cKDTree(A).query(B)[0]
    print(f"  {n} vs sim: p50 {np.median(dB):.3f} p99 {np.percentile(dB, 99):.3f} max {dB.max():.2f} mm")
    for lab, F in (("sim-only", A[dA > 1.0]), (f"{n}-only", B[dB > 1.0])):
        print(f"  {lab} surface pts >1 mm from the other: {len(F)}")
        if len(F) == 0:
            continue
        k, c = np.unique(np.floor(F / 10).astype(int), axis=0, return_counts=True)
        top = np.argsort(-c)[:15]
        print(
            "   cells (10 mm, ha x,y,z centre x count): "
            + "; ".join(f"{(k[i] * 10 + 5).tolist()}x{c[i]}" for i in top)
        )


def zprofile(n, t, z0=-60, z1=-40):
    P = np.vstack([t.sample(400000, seed=7), t.vertices])
    for ey in (40.0, -40.0):
        r = np.hypot(P[:, 0] - 10.35, P[:, 1] - ey)
        row = []
        for z in np.arange(z0, z1, 0.5):
            s = (P[:, 2] >= z) & (P[:, 2] < z + 0.5) & (r < 25)
            row.append(f"{z:+.1f}:{r[s].min():.2f}" if s.any() else f"{z:+.1f}:-")
        print(f"  {n} bore y{ey:+.0f} (z:min r of material within 25 mm): " + " ".join(row))


stats("sim", sim)
stats("print", prt)
rims("sim", sim)
rims("print", prt)
diff("print", prt)
zprofile("sim", sim)
zprofile("print", prt)
if PG:
    pg = to_ha(PG, trimesh.load(PG, force="mesh").extents.max() < 1)
    stats("playground", pg)
    rims("playground", pg)
    diff("playground", pg)
for b in ("left_eye", "right_eye", "bulb"):
    e = trimesh.load(f"{PR}/{b}.stl", force="mesh")
    et = e.copy()
    et.apply_transform(T)
    print(
        f"{b}: raw bounds {e.bounds.round(2).tolist()} | via head transform {et.bounds.round(2).tolist()} "
        f"vol {e.volume / 1000:.3f} cm3"
    )
    ax = int(np.argmin(e.extents))
    o = [i for i in range(3) if i != ax]
    P = np.vstack([e.sample(200000, seed=8), e.vertices])
    c = e.bounds.mean(0)
    r = np.hypot(P[:, o[0]] - c[o[0]], P[:, o[1]] - c[o[1]])
    lo, hi = e.bounds[0][ax], e.bounds[1][ax]
    row = []
    for a in np.arange(lo, hi, 0.25):
        sl = (P[:, ax] >= a) & (P[:, ax] < a + 0.25)
        if sl.any():
            row.append(f"{a - lo:.2f}:{r[sl].min():.2f}/{r[sl].max():.2f}")
    print(f"  {b} along thin axis {ax}, depth from min face -> rmin/rmax about bbox centre: " + " ".join(row))
