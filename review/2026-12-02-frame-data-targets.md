# Frame-data targets — P0 attacks

**Date:** 2 December 2026
**Status:** provisional design targets. They set each move's tactical role before playtesting; playtests decide the final values.
**Machine-readable:** [`tools/frame_targets.json`](../tools/frame_targets.json) · **Test:** [`tools/frame_target_test.py`](../tools/frame_target_test.py)

## Why targets first

The arcade timings were fitted to the animation, so frame data fell out of the motion rather than out of each move's job. The spec (section 5.2) asks for timing that supports a coherent tactical role. These targets fix the roles first; the animation is then retimed to fit them, within a readability limit.

## Reference points

Both games run at 60 fps. Figures are typical values from general knowledge, not checked against current frame-data sites; they vary by character and game version.

| Move type | Tekken, typical | Street Fighter 6, typical |
|---|---|---|
| Jab | i10 | 4 (light punch) |
| Second hit / cross | ~i10–12 in a 1,2 string | 5–7 (medium punch) |
| Mid check kick | ~i12–15 | ~7–9 (medium kick) |
| Launcher / uppercut | ~i13–16 | ~5–6 anti-air to ~10+ heavy |
| High kick / roundhouse | ~i14–20 | ~10–12 (heavy kick) |
| Heavy power move | ~i20–30 | ~20+ (e.g. Drive Impact 26) |

**Direction chosen: Tekken-range startups, not Street Fighter's.**

- **Realistic animation:** our characters are mocap-based with realistic proportions, like Tekken's. Street Fighter's 4-frame normals rely on hand-keyed, exaggerated poses; realistic mocap compressed that far reads as popping.
- **Family audience:** slightly slower startups keep attacks readable for children and new players.
- **Responsiveness comes from elsewhere:** Street Fighter's feel mostly comes from input buffering, cancel windows, short recovery and hitstop. Those are what to borrow from it.

## Convention

- **Startup** is written Tekken-style: `i = contactTick + 1`, because `contactTick` counts from 0.
- **Actionable after contact** is the number of ticks from contact until guard or movement may interrupt the move. The animation may keep playing cosmetically (follow-through, stance bridge) after this point, but those ticks are not punishable recovery.
- **Startup compression** is source startup duration ÷ arcade startup duration. It is capped at **2.5×**: above that, the mocap wind-up becomes too fast to read.

## Targets

| Move | Role | Startup target | Now | Actionable after contact | Now (animation end) | Speed-up needed (now) |
|---|---|---:|---:|---:|---:|---:|
| Jab | fast poke | i10–11 | i11 ✓ | 12–16 | 28 | 1.40–1.75× (1.40×) |
| Cross | follow-up | i12–13 | i15 | 14–18 | 32 | 1.50–1.64× (1.29×) |
| Uppercut | rising punish | i14–16 | i18 | 18–24 | 31 | 1.60–1.85× (1.41×) |
| Front kick | fast mid | i14–16 | i22 | 16–20 | 29 | 2.13–2.46× (1.52×) |
| Side kick | range control | i16–20 | i25 | 20–26 | 35 | 1.37–1.73× (1.08×) |
| Hook | committed close | i18–22 | i25 | 24–30 | 30 | 1.62–2.00× (1.42×) |
| Roundhouse | committed high | i18–22 | i28 | 24–30 | 39 | 1.62–2.00× (1.26×) |
| Body roundhouse | committed mid | i18–22 | i25 | 24–30 | 32 | 1.52–1.88× (1.33×) |
| Spinning back kick | heavy | i26–30 | i35 | 28–36 | 35 | 1.45–1.68× (1.24×) |

"Now" values are from commit `ca34648`. No actionable tick is recorded yet, so the "now" column shows ticks from contact to the end of the animation — what would be punishable if the whole animation counted as recovery.

### Notes per move

- **Every target fits under the 2.5× cap.** The front kick is the tightest at 2.13–2.46×. If its wind-up reads badly at that speed, trim more of the step-in from the source window rather than relaxing the target: a fast mid kick is the move the current set is missing.
- **Committed moves (hook, roundhouses, spin):** the roundhouse's hip turn and supporting-foot pivot are the spec's hard quality gate. Check them visually at the new speed; if the pivot stops reading, take i22 or relax to i24 rather than lose it.
- **Recovery is the biggest gap.** In Tekken a whiffed jab is nearly unpunishable; at 28 ticks after contact ours would not be. Setting actionable ticks fixes this without shortening the animation.
- **Not covered yet:** active frames, hit and block stun, and advantage on hit or block. These depend on the combat engine's hitboxes and reactions; add them to the JSON once it exists.

## Test

`python tools/frame_target_test.py` (after `python tools/prepare_mocap.py`). Kept separate from the `motion_data_test.py` regression suite because it is a gate that currently fails.

| Check | Expected result at `ca34648` |
|---|---|
| Every target move has an arcade clip | pass |
| Startup within target | **fail** — 8 of 9 (only the jab passes) |
| Actionable tick recorded and within target | **fail** — no clip records `actionableTick` yet |
| Startup compression ≤ 2.5× | pass (1.08–1.52×) |
| Role ordering (every pair of roles whose ranges don't overlap keeps that order) | pass (27 pairs) |

These results were predicted from the profiles in `tools/tune_arcade_motion.py` and a Node port of the pipeline; the Python test itself has not yet been run, because Python was unavailable on the authoring machine.

## To make the gate pass

1. Retime the `PROFILES` tick landmarks in `tools/tune_arcade_motion.py` to the startup targets.
2. Add an actionable tick to each profile and export it as `actionableTick` in the arcade JSON.
3. Re-review the roundhouse pivot and front-kick wind-up at normal speed in the lab.
