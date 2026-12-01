# Follow-up review — commit `ca34648`

**Date:** 2 December 2026
**Scope:** `ca34648 fix: address motion review stance, contacts and arcade timing`, read against [the original review](2026-12-02-motion-review.md) and [the response](2026-12-02-motion-review-response.md).
**Method:** full diff read. Python is unavailable on the reviewing machine, so `tools/tune_arcade_motion.py` was ported to Node ([`analysis/tune_port.mjs`](analysis/tune_port.mjs)) with the same profiles, heading, PCHIP warp and stance bridge, then instrumented. Run it with `NOBRIDGE=1` to compare against unbridged output. The Python tests were not run.

## Verdict

Approve, with one fix before retargeting. Findings 1–4 and 9 are resolved properly and the response document is accurate about what remains open. **The new stance bridge introduces foot skating and floor penetration, and the test that should catch it cannot fail.**

## Verified as fixed

- **Stance (finding 1):** the four replacement takes are correct and the lead foot is now asserted for every clip.
- **Roundhouse (finding 2):** G8 is in use; `test_roundhouse` locks in the difference from the front kick.
- **Contact (finding 3):** each contact now lands at, or within two source frames of, peak extension. A reach rule measured from the limb's start position picks the same frames (see *Minor*).
- **Heading (finding 4):** the rotation in `parse()` is correct. Advance travel maps onto +x, and the test confirms it ends with z ≈ 0.
- **Time warp (finding 5):** the PCHIP slopes are the standard monotone (Fritsch–Butland) form, frames are exactly 1/60 s apart, and every warp passes through its landmarks. Peak limb speeds after retiming are now 7.4–15.8 m/s, down from up to 18.7; the jab (7.4) and cross (9.0) are realistic.
- **Tests (finding 9):** the new data tests are a real improvement — with one exception, below.

## Must fix

### 1. Stance bridges cause foot skating and floor penetration

`tune_arcade_motion.py` blends the first 5 and last 7 ticks of every attack towards the stance pose. It rotates bone directions relative to the hips while keeping the hips where the clip had them. Nothing holds the feet in place, so planted feet move and sink into the floor during those 83–117 ms, at the start and end of every attack.

Measured on toes within 5 cm of the floor, in the bridge frames only:

| Attack | Most toe travel, unbridged → bridged | Lowest toe height, unbridged → bridged |
|---|---:|---:|
| Hook | 0.015 → **0.244 m** | +0.5 cm → −0.6 cm |
| Front kick | 0.023 → **0.218 m** | −0.2 cm → **−5.0 cm** |
| Uppercut | 0.017 → **0.181 m** | +0.1 cm → −1.2 cm |
| Body roundhouse | 0.150 → 0.170 m | −0.1 cm → −2.7 cm |
| Side kick | 0.165 → 0.209 m | −0.2 cm → **−3.7 cm** |
| Roundhouse | 0.058 → 0.078 m | +0.1 cm → −4.2 cm |
| Spin | 0.070 → 0.196 m | +0.1 cm → −3.2 cm |

The spec's animation standard rules out persistent foot sliding and clipping. These artefacts sit exactly where attacks join stance, which players see on every attack.

**Fix options:**
- **Re-place the feet:** keep the bone-direction blend, then pin each planted foot to its source position with a two-bone leg solve.
- **Don't bake the bridge:** do the transition at runtime as a crossfade with foot locking — the engine will need this anyway.

### 2. The stance test cannot fail

`test_attack_data` asserts `rel_error(f[0], stance) < .05` and `rel_error(f[-1], stance) < .05`. The bridge weight is exactly 1 on the first and last frame, so both are about 0 by construction, whatever the source take looks like. The unbridged error (`rawStanceError`, recorded but never asserted) is 0.039–0.084 m; seven of nine attacks would fail the 0.05 threshold without the bridge. A badly mismatched replacement take would still pass.

**Fix:** assert `rawStanceError` against a threshold (e.g. < 0.10 m), and add foot checks over the bridge frames — no toe below −1 cm, and planted-toe travel under ~2 cm.

## Should consider

### 3. The jab's recovery is long for a "quick interrupt"

After contact, the jab now runs 28 ticks (previously 13), the cross 32, and the roundhouse 39. If every animated frame counts as recovery, the jab will be heavily punishable on whiff, which contradicts its stated role. `test_tactical_roles` orders contact ticks only, so this is invisible to the tests.

**Suggestion:** record a separate *actionable* tick per move (when guard or movement may interrupt), so the cosmetic tail and bridge don't count as recovery. Add a test that orders actionable recovery as well as startup.

## Minor

- **Contact rule measures position, not reach.** `contact_landmark` uses the limb's absolute x, not its reach from the starting position. For the current profiles both rules give identical frames, so this isn't a bug today. But root travel such as a step-in inflates it, and `next()` raises `StopIteration` if the window's maximum x is ≤ 0.
- **Attacks start off-origin.** Attack clips are not re-origined at tick 0, unlike the footwork cycles: the side kick starts 8.4 cm forward and 2.8 cm lateral. Re-origin before the clips are used for in-game root motion.
- **Footwork cycles aren't loop-checked.** Nothing tests that start and end poses match. The response already acknowledges they aren't seamless; a test would track progress.
- **Stale header text.** The lab subtitle in `lab/index.html` still says "explosive contact".

## Gate status

Agree with the response's gate decision: retargeting experiments can start on the validated strikes, but fix item 1 first or the bridge artefacts will be inherited by every retargeted attack and mistaken for retargeting problems.
