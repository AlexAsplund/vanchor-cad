# vanchor-cad

Parametric CAD for the [Vanchor](https://github.com/AlexAsplund/Vanchor)
trolling-motor autopilot's **watertight worm-gear steering servo**: a
5840-31ZY self-locking worm gearmotor swings the Ø25.4 mm trolling-motor
shaft through 1:1 printed involute gears, with an AS5600 absolute encoder
plus a hall index pulse for zeroing — all inside a sealed, fully
3D-printable housing.

This repo is the hardware companion to the main
**[Vanchor autopilot](https://github.com/AlexAsplund/Vanchor)** project —
the firmware there closes the steering loop on the AS5600/hall feedback
this servo provides.

| | |
|:---:|:---:|
| ![Assembly](ai2/renders/Assembly.png) | ![Quarter cutaway](ai2/renders/Cutaway.png) |
| ![Seal-stack section](ai2/renders/Section.png) | ![Output hub gear](ai2/renders/HubGear.png) |

## Layout

| Directory | Generation | Status |
|---|---|---|
| [`ai2/`](ai2/README.md) | **v3 — current.** Parametric build123d model: sealed hub in twin TC 35×47×7 lip seals, silicone form-in-place gasket, keyed hex drive, hall-indexed AS5600, FDM-tolerance fits, test coupons. STL/STEP in `ai2/out/`, renders in `ai2/renders/`. | active |
| [`ai/`](ai/README.md) | v2 — first watertight parametric rewrite (1:1 m2 z24, TPU gasket). | frozen |
| [`original/`](original/README.md) | v1 — original Fusion 360 STL export (not water-tight). | frozen |

## Quickstart

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python ai2/servo.py        # regenerate STL + STEP into ai2/out/
.venv/bin/python tools/verify.py     # interference / stack-up / overhang checks
```

Print settings per part, BOM, sealing strategy and assembly order:
[`ai2/README.md`](ai2/README.md). Print `ai2/out/TestFit.stl` first to
validate the fits on your printer.

## For agents / contributors

Read [`AGENTS.md`](AGENTS.md) — toolchain constraints (aarch64: build123d,
not CadQuery), the mandatory verification loop, FDM tolerance doctrine and
the interfaces that must not drift. Claude Code users get the
[`servo-cad`](.claude/skills/servo-cad/SKILL.md) skill enforcing the
workflow, plus a bundled copy of the
[`parametric-3d-printing`](.claude/skills/parametric-3d-printing/SKILL.md)
skill (headless STL preview tooling; PolyForm Noncommercial 1.0.0 — see its
[LICENSE](.claude/skills/parametric-3d-printing/LICENSE)).
