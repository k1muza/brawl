# Original-body baseline and independent garment experiment

Gate: FAIL for production retarget. This checkpoint preserves the original Quaternius body geometry, topology and weights; it does not approve the current rigs for P0.

## What changed

- Reimported original Superhero_Male/Female bodies. SHA-256 fingerprints cover source body vertex coordinates, polygon connectivity and vertex weights; asserted identical before and after garment generation and new retarget.
- Used UAL1_Standard.glb, pinned SHA-256 69591853d817488edaa8fd9bf8fc1d821eaeaf789f8627b3cd23b41c4ed67997. Eight native motions adapted from the mannequin rig using rest-frame-conjugated local rotational deltas, leg-length-scaled root/pelvis translation, no scaling of the target body. These are a native-library baseline, not direct source animation identity.
- Separate shirt, trousers, boots and wrist wraps generated from a copy of the weighted body, welded coincident garment vertices, cut/offset and thickened shell. Original body not edited, deleted, or hidden. Separate hair attachment. Weld reduces visible seams, but crotch distortion and skin clipping remain, especially in wide stance and kicks.
- Five experimental ACCAD moves (stance, jab, highGuard, front, roundhouse) use native-calibrated anatomical bend planes, native fist grip, foot direction/up orientation and a constant grounding offset calibrated using the actual bare body in reference stance. No planted-foot IK or dynamic floor correction. Retarget candidate is separate from original 21-move lab.

## Measured results

Reimported actual GLBs and evaluated every frame of 8 native clips and 5 plane candidates for each fighter. Compared native idle vs previous ACCAD stance as diagnostic only: these are different poses. Native crouch still produces high hip-edge strain; the underlying native transfer and target skinning must also be tested with isolated joint poses. No claim that the source rig is defective.

| Test | Atlas | Nova |
|---|---:|---:|
| Native idle hip p99 edge ratio |1.95x|1.79x|
| Native jab hip p99 |2.24x|2.09x|
| Native crouch hip p99 |3.87x|3.33x|
| New ACCAD stance hip p99 |3.59x|4.00x|
| New ACCAD roundhouse hip p99 |4.64x|4.47x|
| Old ACCAD roundhouse bare/painted body minimum Z | -43.0 mm | -39.9 mm |
| New ACCAD roundhouse original body minimum Z | -22.0 mm | -18.6 mm |

Topology differs between old fitted and original models, so edge-quantile ratios are not strictly paired comparisons. Body minima are NOT boot-sole clearance. New stance visibly improves fist orientation, but lower body still distorted; roundhouse and guard inspected in browser. The new outfit has less exaggerated seams after welding; some crotch clipping remains. No foot-lock, runtime transition or collision acceptance. Browser 26 exported clips across both variants pass playback/selection, 4 separate garment nodes per character, garment toggles, exact intended ACCAD clip durations and no JS errors. No device performance assessment.

## Review links and reproduction

- /native-character-lab.html — eight native motions; garment toggle.
- /plane-character-lab.html — five unapproved retarget experiments; garment toggle.
- /character-lab.html — previous 21-motion checkpoint preserved.
- Blender checkpoints reference/quaternius/{male,female}-native-original.blend, *-native-clothed.blend, *-plane-candidate.blend.

Run python tools/prepare_mocap.py and python tools/prepare_quaternius.py; install the pinned Three.js through tools/fetch_character_candidates.py if missing. For each male/female, run blender -b -t 2 -P tools/quaternius_native_baseline.py -- male, then quaternius_separate_garments.py, then quaternius_plane_candidate.py. Run blender -b -t 2 -P tools/audit_character_variant.py -- native male and -- plane male (repeat female). Then python tools/quaternius_baseline_test.py against running lab.

Next gate: isolate thigh/pelvis skinning under controlled angles; compare identical original topology under old vs new pose methods; use correct source rotation/axis calibration and pose correction with a truly planted-foot IK solver. Validate actual garment surface clearance and replace body-derived shells with authored garment geometry if needed. Do not broaden to 21 motions until representative poses pass.
