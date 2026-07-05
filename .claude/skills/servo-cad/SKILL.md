---
name: servo-cad
description: Use when changing ANY geometry, dimension, tolerance or parameter of the Vanchor steering-servo CAD in this repo (ai2/servo.py) — regenerating STLs, adjusting fits, adding features, or diagnosing print/assembly problems. Enforces the build → verify → render → document loop.
---

# Vanchor servo CAD — change workflow

Read `AGENTS.md` at the repo root first — it holds the toolchain constraints
(aarch64: build123d only, CadQuery does not install), the design doctrine
(FDM tolerances, boolean hygiene, print orientations, the seal-annulus
keep-out, torque-path rules) and the frozen interface table.

## The loop (all steps mandatory)

1. **Edit parameters, not geometry, when possible.** All values live in the
   `P` dataclass in `ai2/servo.py`; derived stack heights cascade through
   `@property`. Magic numbers in function bodies are a smell.
2. **Rebuild**: `.venv/bin/python ai2/servo.py`
3. **Verify**: `.venv/bin/python tools/verify.py` — must print
   `VERIFY PASSED`. Never skip: it covers watertightness, pairwise
   interference, axial stack-up worst cases, keyed-hex uniqueness and the
   45° overhang budget. A change that "obviously can't affect" these has
   broken them before (tangent unions, cut-before-union ordering).
4. **Render** changed parts with the bundled preview tool:
   `.venv/bin/python .claude/skills/parametric-3d-printing/preview.py
   ai2/out/<Part>.stl ai2/renders/<Part>.png --views multi`
   and LOOK at the image before claiming success.
5. **Document**: if dimensions, BOM items, fits or print settings changed,
   update the matching table in `ai2/README.md`.
6. Commit source + regenerated out/ + renders together.

## When adding a new mating fit

Add a coupon for it to `test_coupons()` in the same change — `TestFit.stl`
exists so tolerances are validated in a minutes-long print before the
day-long housing print. A fit without a coupon is untested.

## When something won't print / fit

- Check the FDM tolerance table in AGENTS.md before touching geometry —
  most "doesn't fit" reports are hole shrinkage, not design error.
- For droop/support complaints, run the overhang scan in `tools/verify.py`
  and fix geometry (45° transitions), never answer "enable supports".
