#!/usr/bin/env python3
"""Full design verification for ai2/servo.py — run after ANY geometry change.

    .venv/bin/python tools/verify.py

Checks (exit 1 on any failure):
  1. every exported STL is watertight
  2. pairwise boolean interference of all parts in assembly position
  3. axial stack-up worst cases (hub float on its thrust rim, pinion press
     depth on the D-shaft) — nominal-position checks alone once hid a real
     pinion-vs-cone collision
  4. keyed hex uniqueness: coupler fits the hub at 0 deg only
  5. overhang scan: no printable part exceeds 45 deg above the first layer
     (self-bridging flat ceilings like counterbores are tolerated)
"""
import math
import os
import sys

import numpy as np
import trimesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AI2 = os.path.join(ROOT, "ai2")
PRINTED = ["Housing", "Lid", "HubGear", "Pinion", "Coupler", "SplashCap",
           "Strap", "TestFit"]
failures = []


def check(ok, msg):
    print(("  ok   " if ok else "  FAIL ") + msg)
    if not ok:
        failures.append(msg)


def main():
    # ---- build parts from source ------------------------------------------
    src = open(os.path.join(AI2, "servo.py")).read().replace(
        'if __name__ == "__main__":', "if False:")
    ns = {"__file__": os.path.join(AI2, "servo.py")}
    exec(compile(src, "servo.py", "exec"), ns)
    from build123d import Pos, Rot
    p = ns["p"]
    parts = {
        "HubGear": ns["hub_gear"](),
        "Coupler": ns["coupler"](),
        "SplashCap": ns["splash_cap"](),
        "Housing": ns["housing"](),
        "Lid": ns["lid"](),
        "Strap": ns["strap"](),
        "Pinion": Pos(0, p.cd, 0) * Rot(0, 0, 180.0 / p.teeth_p)
        * ns["pinion"](),
    }

    def overlap(a, b):
        inter = a & b
        return inter.volume if inter else 0.0

    print("[1/5] watertight STLs")
    for n in PRINTED:
        path = os.path.join(AI2, "out", f"{n}.stl")
        if not os.path.exists(path):
            check(False, f"{n}.stl missing - run ai2/servo.py first")
            continue
        check(trimesh.load(path).is_watertight, f"{n}.stl watertight")

    print("[2/5] pairwise interference (assembly position)")
    names = list(parts)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            v = overlap(parts[names[i]], parts[names[j]])
            check(v <= 0.01, f"{names[i]} x {names[j]} ({v:.2f} mm3)")

    print("[3/5] axial stack-up worst cases")
    hub = parts["HubGear"]
    for dz_hub, dz_pin in ((-0.4, 1.0), (0.7, -1.0)):
        pin = Pos(0, p.cd, dz_pin) * Rot(0, 0, 180.0 / p.teeth_p) * ns["pinion"]()
        h = Pos(0, 0, dz_hub) * hub
        for other in ("Housing", "Lid", "Coupler"):
            v = overlap(h, parts[other])
            check(v <= 0.01, f"hub@{dz_hub:+.1f} x {other} ({v:.2f} mm3)")
        v = overlap(h, pin)
        check(v <= 0.01, f"hub@{dz_hub:+.1f} x pinion@{dz_pin:+.1f} ({v:.2f} mm3)")

    print("[4/5] keyed hex uniqueness")
    check(overlap(hub, parts["Coupler"]) <= 0.01, "correct orientation fits")
    for a in range(60, 360, 60):
        v = overlap(Rot(0, 0, a) * hub, parts["Coupler"])
        check(v > 1.0, f"rotation {a} deg blocked ({v:.1f} mm3)")

    print("[5/5] overhang scan (>45 deg above first layer)")
    # tolerated flat self-bridging ceiling area per part, mm^2
    bridge_budget = {"Housing": 1100, "Lid": 400, "HubGear": 700,
                     "Pinion": 250, "Coupler": 600, "SplashCap": 30,
                     "Strap": 120, "TestFit": 150}
    for n in PRINTED:
        m = trimesh.load(os.path.join(AI2, "out", f"{n}.stl"))
        nz = m.face_normals[:, 2]
        zc = m.triangles_center[:, 2]
        a = m.area_faces
        steep = (nz < -math.cos(math.radians(44.0))) & (zc > 0.3)
        area = a[steep].sum()
        check(area <= bridge_budget[n],
              f"{n}: {area:.0f} mm2 overhung (budget {bridge_budget[n]})")

    print()
    if failures:
        print(f"VERIFY FAILED: {len(failures)} problem(s)")
        return 1
    print("VERIFY PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
