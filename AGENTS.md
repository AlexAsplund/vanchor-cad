# Agent instructions — vanchor-cad

Parametric CAD for the [Vanchor](https://github.com/AlexAsplund/Vanchor)
trolling-motor autopilot's **watertight steering servo**. Everything here is
code-generated; STLs and STEPs are build artifacts committed for convenience.
The current design is **`ai2/servo.py`** — edit that, never the STLs.

## Toolchain (non-negotiable)

- **build123d + bd_warehouse** (`SpurGear`) in a Python venv. This
  environment is **aarch64: CadQuery does NOT install** (no compatible OCP
  wheels) — do not try. OpenSCAD is unavailable.
- Setup: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`
- Regenerate: `.venv/bin/python ai2/servo.py` → print-oriented STL + STEP in
  `ai2/out/`.
- Renders: `.venv/bin/python .claude/skills/parametric-3d-printing/preview.py
  ai2/out/<Part>.stl ai2/renders/<Part>.png --views multi`
- All dimensions are **mm**. All design values live in the `P` dataclass;
  derived geometry is `@property` — change parameters, not magic numbers.

## Mandatory verification — run after ANY geometry change

```bash
.venv/bin/python ai2/servo.py && .venv/bin/python tools/verify.py
```

`tools/verify.py` must exit clean. It checks, in order:

1. **Watertight meshes** — every exported STL.
2. **Pairwise boolean interference** of all parts in assembly position
   (pinion translated to CD and rotated half a tooth pitch).
3. **Axial stack-up worst cases** — nominal positions are NOT enough. The
   hub floats −0.4/+0.7 on its thrust rim; the pinion's press depth on the
   D-shaft varies ±1.0. A real collision was once hidden exactly here
   (pinion teeth vs the hub cone's base rim).
4. **Keyed-hex uniqueness** — the coupler must fit the hub at 0° and be
   physically blocked at every other 60° position.
5. **Overhang scan** — no printable part may have downward-facing area
   steeper than 45° (above the first layer). Standard self-bridging features
   (counterbores, nut-pocket ceilings, gland crown, ≤5 mm bridges) are the
   only tolerated flat ceilings.

## Design doctrine (learned the hard way — do not regress)

- **FDM tolerances**: edge-to-edge CAD fits do not survive printing. Holes
  shrink 0.2–0.4 mm, outer corners bulge. Sliding fits ≥0.25/side, press
  fits modeled ~0.25 oversize, nut/TO-92 pockets +0.2–0.3, gear centre
  distance +0.4. When adding a fit, add a coupon for it to `TestFit.stl`.
- **Boolean hygiene**: never model tangent unions (boss tangent to a wall →
  non-watertight STL; embed 0.3 mm). Union structural additions BEFORE
  cutting sockets/pockets through them. Fillet/chamfer clean primitives
  before cutting. `Rot(90,0,0) * Cylinder(align=MIN)` extends toward −Y —
  check cut directions.
- **Print orientation is part of the design**: every part must print
  support-free. The hub prints hex-down (45° cone bridges gear OD → seal
  land); the lid prints top-face-down (all underside bosses point up); the
  coupler prints clamp-end-down (lugs reach the bed). Exports are
  re-oriented by `zero(part, flip)` — keep it that way.
- **The seal annulus owns r17.5–26 above and below the hub** (TC 35×47×7
  pockets + thrust rim). Nothing else fits there — this is why the AS5600
  and index magnets both live on the pinion.
- **Sealing boundary**: no fastener or feature may create a channel from
  outside to inside. Screw bosses are blind; motor is clamped, not bolted;
  wiring exits only via the PG7 gland. Lid seals with a neutral-cure
  silicone bead in the rim channel (never acetic-cure — it corrodes
  electronics).
- **Torque path is the fuse**: 1:1 z24/z24 m2 keeps stall tooth stress
  ~35 MPa in PETG. Do not shrink the pinion (smaller radius = more tooth
  force from the same self-locking worm motor) and do not hollow the gear
  webs.
- **Alignment chain**: keyed hex (one orientation), gear-mesh witness rule
  (hub key rib faces the pinion's index-magnet pocket), shaft clamp is
  friction (point the motor forward before clamping).

## Interfaces that must not drift

| Interface | Value |
|---|---|
| Trolling-motor shaft | Ø25.4 (1") |
| Motor | 5840-31ZY worm gearmotor, 20 rpm: gearbox 58.2×40×34, can Ø31×57, 8 mm D-shaft ×15 (13 flat), axis 20 from gearbox end |
| Seals | 2× TC 35×47×7 on Ø35 hub lands |
| Encoder | AS5600 on pinion axis, Ø6×2.5 diametric magnet, chip gap ~0.9 |
| Index | Ø4×2 axial magnet at r17.5 on the pinion + TO-92 hall in a lid boss |
| Gland | PG7 (Ø12.2) |

## Workflow for changes

1. Edit `P` / geometry in `ai2/servo.py`.
2. Rebuild + `tools/verify.py` (must pass).
3. Re-render changed parts; regenerate `Section.stl`/`Cutaway.stl` if the
   assembly changed.
4. Update `ai2/README.md` (dimensions, BOM, print-settings table) if
   user-facing values moved.
5. Commit generated STL/STEP/renders together with the source change.

`ai/` (v2) and `original/` (v1 Fusion export) are frozen history — do not
edit them.
