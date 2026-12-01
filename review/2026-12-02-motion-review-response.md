# Response to motion review (2 December 2026)

Reviewed against the archive and implementation at ac577ac. The original review remains unchanged as a historical record.

| Finding | Disposition | Evidence / remaining limitation |
| --- | --- | --- |
| 1 | Corrected | Four replacement takes; right-foot lead asserted at first and last frames of all prepared movements. Reverse squat is explicitly derived from the compatible source rather than misaligned D13. |
| 2 | Corrected | G8 chosen. From start to peak foot height, hip angular range 153.3 vs 12.9 degrees (front), support-foot range 120.3 vs 56.7, foot arc 210.4 vs 48.6. This window differs from the review's lift-to-peak measurements. Actual mesh acceptance still pending. |
| 3 | Corrected | First 95% forward reach in a selected strike window; nine contacts occur on outward movement. Ratios 0.9503–1.0000. Markers are candidate contact landmarks, not actual collision frames. |
| 4 | Corrected | Single 53.158-degree stance-relative heading calibrated to Advance; full advance ends at x=3.50318 m, z=0 m. Individual clips may have lateral displacement; runtime targeting/retargeting still needs inspection. |
| 5 | Corrected timing implementation | Exact 60 Hz, monotone C1 cubic warp, strike average playback rate >= anticipation rate, lower peak hand velocities than previous aggressive retime. Some low-motion recovery footage can still be compressed more than the strike. Timing remains provisional; derivative continuity applies to the warp, not necessarily source joint velocities. |
| 6 | Partial | G2 retained and labeled step-in front kick with preserved root travel. G18 alternative travels 0.772 m and is not automatically superior. Foot skating has NOT been corrected; require planted-foot and lift review on mesh before P0 approval. |
| 7 | Candidate roles established | Jab contact tick 10, cross 14, uppercut 17, front 21, roundhouse 27, spin 34. Front is quicker and less committed than roundhouse. No assertion of final game balance until actual hit/guard/punish tests. |
| 8 | Partial | Four shortened footwork cycles extracted. Standing low block and deep squat explicitly labeled source studies; actual crouching guard, shallow gameplay crouch, low sweep, hit reactions, knockdown and get-up remain outstanding. Duck's lateral travel requires explicit root handling in single-axis combat. |
| 9 | Added | Seven data-test groups cover source lead, heading, exact ticks, ordered landmarks, stance bridges, contact thresholds and direction, strike rate, monotonicity/derivative continuity, bone lengths, roundhouse differences, tactical startup ordering and shortened footwork. Browser regression also passes all 21 movements/13 arcade options. |

## Additional source screening

Extended_1 (20.07 s), Extended_2 (17.73 s), Extended_3 (53.00 s), Form_1 (18.50 s) and G18 PushKickRight were inspected quantitatively for foot height, hip height and travel. Extended_3 reaches a minimum hip height of 0.274 m, making it worth a targeted low-motion/ground-transition inspection. These aggregate metrics cannot identify a genuine sweep or hit reaction; no unverified clip has been promoted.

## Gate decision

The four critical source/timing findings are addressed and retargeting experiments may proceed on the validated strikes, but the P0 animation library is not complete. Do not approve the final animation gate until the actual clothed meshes, contact/foot lock, stance transitions, missing defensive/reaction coverage, and normal-speed playtests pass. Prioritize those gaps before broadening the move list. No paid assets or old prototype assets introduced.
