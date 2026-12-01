# Motion review — P0 asset validation

**Date:** 2 December 2026
**Scope:** the 21 ACCAD Male2 takes selected in `tools/prepare_mocap.py` and the nine arcade retimes in `tools/tune_arcade_motion.py` (state at commit `affaeac`).
**Method:** measured from the source BVH data, not judged from playback alone. The archive (`reference/accad/Male2_bvh.zip`, SHA-256 matches `P0-ASSET-VALIDATION.md`) was parsed with a Node port of the project's forward-kinematics code (same rotation order, unit scaling and heading normalisation). Scripts are in [`analysis/`](analysis/).

## Summary

Hold retargeting until four issues are fixed. The spec's hard gate, a roundhouse plainly distinct from the front kick, **is achievable with this archive**, but not with the take currently selected. Three of the four fixes are cheap.

What is already sound:

- Forward kinematics, rotation order and bone-length preservation are correct; the arcade resampler keeps segment lengths exact.
- Licence, attribution and checksum provenance are recorded properly.
- The arcade retime does not make any recovery faster than its strike (checked for all nine attacks).

## Findings (priority order)

### 1. The library mixes two stances — critical, cheap fix

Jab (`E1_JabLeft`), cross (`E4_CrossRight`), roundhouse (`G9_RoundhouseRight`) and body roundhouse (`G15_RoundhouseBodyRight`) are recorded **left-foot-lead**. The other 17 clips — stance, footwork, guards, hook, uppercut, front kick, side kick, spin — are **right-foot-lead**. In game, every jab would need a stance switch first. Per-clip normalisation hides this in the lab because each clip is aligned separately.

**Fix:** swap sources in `tools/prepare_mocap.py`. The archive's mirror takes are all right-foot-lead and match the rest of the library:

| Current | Replacement | Striking limb becomes |
|---|---|---|
| `E1_JabLeft` | `E2_JabRight` | `RightHand` |
| `E4_CrossRight` | `E3_CrossLeft` | `LeftHand` |
| `G9_RoundhouseRight` | `G8_RoundhouseLeft` | `LeftFoot` |
| `G15_RoundhouseBodyRight` | `G14_RoundhouseBodyLeft` | `LeftFoot` |

Frame landmarks in `PROFILES` must be re-picked for the new takes, and labels in `lab/review.js` updated.

### 2. G9 is the wrong roundhouse for the hard gate; G8 is much better

| | Front kick (G2) | Roundhouse G9 (current) | Roundhouse G8 (proposed) |
|---|---:|---:|---:|
| Lead-in from rest | 0.57 s | **0.07 s** (starts mid-kick) | 0.40 s |
| Hip rotation, foot lift → peak | 7° | 55° | 94° |
| Supporting-foot pivot | 21° | **22°** | 65° |
| Kicking-foot sweep around the hip | 8° | 191° | 195° |
| Start pose vs stance (mean joint distance) | 0.06 m | **0.26 m** | 0.04 m |
| Returns to starting stance | yes | **no** (stance switches) | yes |

In G9 the kicking foot is already moving at 9 m/s by frame 6, so the arcade "anticipation" segment is actually the kick. Its supporting-foot pivot is no larger than the front kick's, which fails the spec's roundhouse criterion. G8 meets all three roundhouse criteria (pivot, hip rotation, sweeping arc) by a wide margin over the front kick.

### 3. Contact landmarks are mistimed

- **Jab, cross, front kick:** the contact frame falls 1–2 source frames (33–67 ms) *after* full extension, so the limb is already retracting. The front kick is 6 cm short of full reach and moving back at 5.7 m/s at the marker.
- **Roundhouse, side kick:** contact lands on a held extension with the foot nearly still (0.5 and 1.6 m/s), after the fast sweep has finished. Peak foot speed occurs at source frame 8 (roundhouse) and 19 (side kick); contact is marked at 12 and 24.

Extension (limb end to limb root, metres) around the marked contact frame `[c]`:

| Clip | c−4 | c−3 | c−2 | c−1 | [c] | c+1 | Limb speed at c |
|---|---:|---:|---:|---:|---:|---:|---:|
| Jab | 0.34 | 0.44 | 0.52 | 0.52 | **0.50** | 0.43 | 2.2 m/s |
| Cross | 0.29 | 0.40 | 0.52 | 0.54 | **0.50** | 0.47 | 2.8 m/s |
| Front kick | 0.60 | 0.74 | 0.85 | 0.84 | **0.79** | 0.69 | 5.7 m/s |
| Roundhouse (G9) | 0.68 | 0.81 | 0.85 | 0.85 | **0.84** | 0.83 | 0.5 m/s |
| Side kick | 0.83 | 0.85 | 0.84 | 0.84 | **0.84** | 0.82 | 1.6 m/s |

**Fix:** define contact as the first frame reaching ~95% of maximum reach along the attack line, and add an automated check for it. The spec requires a strike to visually connect when damage is applied; a retracting or stationary limb at contact undermines that.

### 4. Heading normalisation does not match the attack line

`prepare_mocap.py` sets "forward" perpendicular to the hip axis at frame 0. In a bladed fighting stance the line to the opponent is 50–60° away from that axis: the front kick lands at 53°, the side kick at 63°, the jab at −60° (opposite stance), and Advance travels at 53°. Consequences:

- The lab's **Side** camera is not side-on to the attack, so front-kick and roundhouse comparisons in that view are oblique.
- The single-axis game will hit the same offset on every clip.

**Fix:** derive one heading per stance (e.g. from Advance travel direction or a straight strike) and apply it to every clip in that stance.

### 5. The arcade retime works against its own goal

Playback rate per segment (wind-up → strike → follow-through → recovery):

| Clip | Rates | Note |
|---|---|---|
| Jab | 2.67× → **2.0×** → 2.86× → 4.83× | strike slower than wind-up |
| Hook | 2.11× → **2.0×** → 2.67× → 3.67× | strike slower than wind-up |
| Front kick | 2.41× → **1.67×** → 2.05× → 2.28× | strike slower than wind-up |
| Roundhouse (G9) | 1.33× → 1.82× → 2.16× → 2.14× | |

- **Strike is slowed, not sped up** in the jab, hook and front kick — the opposite of the stated "explosive contact" intent.
- **Jerky joins:** the warp is piecewise linear, so limb speed jumps where segments meet. A smooth monotone (e.g. cubic Hermite) warp would remove this.
- **Punches end up very fast:** after retiming, peak hand speed is 17.6 m/s (hook) and 18.7 m/s (uppercut), roughly twice real speed — about 30 cm per frame at 60 Hz, which risks reading as popping rather than speed and will need swept collision. Compress wind-up and recovery more and the strike less.

Minor: the resampler uses `dt = duration / round(duration × 60)`, so output is close to but not exactly 60 Hz. Frame data should land on exact 1/60 s steps.

### 6. The front kick includes a rear-foot step-in

The rear toe travels ~0.55 m in four source frames while staying within 3 cm of the floor, and the root moves 0.36 m forward. On a mesh this will read as skating. Either treat it as a step-in teep with lifted foot and real root motion, or evaluate another take (`G18_PushKickRight` has a better knee chamber but lands 0.78 m forward).

### 7. Arcade timings don't yet give each move a clear role

Startup at 60 Hz (contact time × 60):

| Jab | Cross | Hook | Uppercut | Front kick | Roundhouse | Body roundhouse | Side kick | Spin |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 11 | 13 | 17 | 15 | 18 | 16 | 17 | 19 | 25 |

The roundhouse is both faster and longer-reaching than the front kick (0.62 m vs 0.50 m past the front toe), leaving the front kick no role beyond being a mid-height attack. Set target frame data per tactical role first, then fit animation timing to it. These numbers will change anyway once findings 1–3 are applied.

### 8. P0 coverage gaps (in addition to those in `P0-ASSET-VALIDATION.md`)

- **No crouching guard:** "Low block" (`E18_BlockMiddleLow`) is a standing block; hips drop only 2 cm.
- **Crouch:** `D14_ReadyToCrouch` is a 3.3 s transition into a deep squat (hips at 0.42 m), not a gameplay crouch.
- **Footwork:** Advance, Retreat, Dash and Backdash are 4–8 s multi-step takes. Single cycles must be extracted; "Dash" covers 3.9 m over several steps, not one dash.
- **Duck:** usable — the head drops 42 cm, clearing high strikes whose contact heights are 1.43–1.53 m — but it carries the body 0.56 m forward, which needs root-motion handling.
- Still missing from the archive entirely: low sweep, hit reactions, knockdown, get-up. (`Extended_1–3` and `Form_1` were not scanned and may be worth checking for a sweep.)

### 9. No tests on the motion data

`tools/review_test.py` covers the lab UI only. Suggested data assertions:

- every clip uses the same lead foot;
- each clip's start and end pose is within ~5 cm (mean joint distance) of stance;
- contact frame is at ≥95% of maximum reach along the attack line;
- phase landmarks are strictly increasing and exported frames are exactly 1/60 s apart.

## Recommended next steps

1. Swap the four mismatched sources (finding 1), using G8 for the roundhouse (finding 2).
2. Re-pick landmarks with the reach-based contact rule (finding 3) and fix heading normalisation (finding 4).
3. Replace the linear time warp with a smooth one and rebalance segment rates (finding 5).
4. Add the data tests (finding 9), then re-run this review before retargeting.

## Reproducing the numbers

Requires Node and `unzip`, with the archive at `reference/accad/Male2_bvh.zip` (`python tools/prepare_mocap.py` downloads it).

```sh
ZIP=reference/accad/Male2_bvh.zip
node review/analysis/metrics.mjs "$ZIP"   # per-clip metrics, arcade windows, 60 Hz startup
node review/analysis/checks.mjs  "$ZIP"   # stance lead foot, G9 start, front-kick step, contact extension
node review/analysis/kicks.mjs   "$ZIP"   # kick comparison including unused alternates (G8, G11, G14, G18)
node review/analysis/speeds.mjs  "$ZIP"   # peak limb speed per arcade segment
```

`analysis/analyze.mjs` is the shared BVH parser (port of `parse()` in `tools/prepare_mocap.py`). Pivot, rotation and arc figures are cumulative horizontal yaw changes between the named frames; "lead foot" is the foot whose toe points along the line from the other foot.
