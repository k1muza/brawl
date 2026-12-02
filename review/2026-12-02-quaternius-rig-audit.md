# Quaternius outfit checkpoint — independent mesh/rig assessment

Audited commit 50a5f248b2ce9df387f782522945a627b33f9a12. Gate: FAIL. No model, animation or lab changes in this review.

## Scope
Reimport each actual GLB into Blender, mute NLA, evaluate all 21 named actions at every 60 Hz sample (1,026 samples per fighter, 2,052 total). Evaluate skinned body vertices and joint positions. Inspect browser stance, high guard and side-kick screenshots, alongside previous roundhouse and user screenshot. Compare unmodified original body against fitted body using the same saved Blender actions, after verifying identical rest matrices. Visual findings subjective; no complete human normal-speed playback approval or device benchmark.

| Metric | Atlas | Nova |
|---|---:|---:|
| Bones |65|65|
| Exported body vertices |10646|10581|
| Exported body triangles |16718|16744|
| Unweighted body vertices |0|0|
| Maximum weight sum error |1.19e-7|1.23e-7|
| Coincident bind vertex pairs inspected |1910|1831|
| Maximum seam separation |0|0|
| Samples with body below reference z=-10 mm |970/1026|957/1026|
| Samples with body below visible floor z=-25 mm |288/1026|252/1026|
| Clips with visible floor penetration |13/21|14/21|
| Worst reference-floor body minimum |-44.1 mm (side tick 26)|-40.5 mm (bodyRoundhouse tick 23)|
| Worst hip p99 edge stretch |3.96x|3.60x|
| Worst shoulder p99 edge stretch |3.30x|2.48x|
| Worst knee p99 edge stretch |2.15x|2.11x|
| Worst hand-region p99 edge stretch |1.63x|1.62x|

Edge ratios use local bind edges >4 mm and geometric regions, not anatomical strain measurements. Near-ground foot-centroid accumulated travel in stance is 14.8/18.8 cm for male left/right and 15.5/19.3 cm for female; includes genuine pivot/rocking and is NOT planted-foot slip measured with a contact classifier. Retarget uses one constant grounding offset per character and no IK. Sole clearance fails. Crotch and shoulder distortion is apparent. Hands do not convincingly close; original approximate finger curl and direction-only aim lack a wrist/axial-twist solution. No confirmed self-intersection count; visual apparent overlap is not a quantified intersection test.

Base comparison: same Blender action, original body vs outfit, identical rest matrices. At male side kick tick 24 hip p99 4.57x original vs 4.23x outfit; female spin tick 29 hip 4.60x original vs 3.83x outfit. Thus the clothing is not the sole cause. Original native animation deformation was not assessed; cannot declare source rig inherently defective. Root cause hypotheses: direction-only rotations discard axial twist; parent-relative shortest-arc aim can produce incorrect thigh, elbow, wrist and ankle orientation; original weight distribution and linear skinning may contribute. Diagnose via isolated joint pose tests and source BVH rotation channels, not indiscriminate weight edits.

## Recommended corrective sequence
1. Return to base rig; test isolated hip flexion, abduction, shoulder elevation, forearm roll, wrist, fist and ankle. Compare native and retargeted motions.
2. Rebuild retarget using source rotation/orientation data and calibrated anatomical axes, preserving valid target rest transforms and adding joint-plane/twist constraints. Correct closed fists separately.
3. Plant support foot using contact-aware IK and sole mesh clearance; distinguish intentional pivots and steps from sliding. No artificial global height adjustment to hide failure.
4. Fix confirmed skin-weight issues and add corrective deformation where needed. Validate in exported GLBs, not solely in Blender.
5. Replace material-painted clothing with properly shaped garments, seams, cuffs and actual footwear; retain muscular silhouette. Validate against stance, jab, high guard, front kick and roundhouse before extending all 21.
6. Re-evaluate against P0 visual gate before combat engine work. Suggested diagnostic thresholds: no visible floor penetration >5 mm, no uncontrolled planted-foot sliding >2 cm within a classified contact interval, visually approved wrist/fist and hips/shoulders, no visible self-intersection. Edge stretch diagnostic needs calibrated region-specific targets, not a blanket 1x limit.

Reproduce: blender -b -t 2 -P tools/audit_quaternius_mesh.py -- male (repeat female); JSON results under reference/quaternius/audit-*.json. Base comparison: blender -b -t 2 -P tools/compare_quaternius_base.py -- <project directory> male (repeat female). The tests are diagnostic and intentionally do not imply acceptance.
