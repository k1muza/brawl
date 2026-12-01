# Response to follow-up review (2 December 2026)

Review: [2026-12-02-motion-review-followup.md](2026-12-02-motion-review-followup.md), on ca34648.

## Resolutions

| Finding | Resolution | Evidence |
| --- | --- | --- |
| Baked stance bridge skating and floor penetration | Removed the baked bridge (review option 2). Preserve source trajectories; defer contact-aware crossfade to runtime. | Independently reconstructed unbridged positions match exported foot and toe positions within 0.01 mm in former bridge windows. Minimum toe height approximately -2.4 mm, above the -10 mm tolerance. No added low-toe travel beyond serialization tolerance. |
| Tautological stance test | Test actual exported unbridged endpoint error and compare to recorded raw stance error. | All nine attack endpoint errors below 0.10 m (roughly 0.039–0.084 m); the test can now reject mismatched source takes. |
| Jab recovery | Record a separate candidate actionable tick; test relative recovery ordering. | Jab 12 ticks after contact, cross 16, front 22, roundhouse 25, spin 27. These are proposed interruption points, contingent on runtime transition validation. |
| Contact measured as absolute position | Measure displacement from strike's initial limb position and reject non-positive excursions clearly. | Translation-invariance regression including negative coordinate origin; all nine contact source frames remain unchanged. Root travel contributes to world-space displacement and is recorded separately. |
| Attack initial offset | Re-origin x/z at first arcade sample. | All attack root origins exactly x=z=0, source root height/travel preserved. |
| Loop checks | Measure root-relative endpoint pose error, store it in footwork metadata and assert below 0.05 m. | Advance 0.0165 m, retreat 0.0322 m, dash 0.0371 m, backdash 0.0450 m. Not proof of seamless loop velocities or foot locking. |
| Stale subtitle | Updated lab header, transition explanation and candidate actionable-tick display. | Browser regression passed. |

## Important scope boundary

Removing the bridge avoids introducing new skating; it does not correct skating already in the source takes. For example, some source low-toe movement exceeds 2 cm because of steps/pivots or capture artifacts. A universal 2 cm travel cap on all low toes would falsely reject genuine movement. Instead this regression compares exported positions against their unbridged reference, checks for new travel, and enforces the floor-penetration tolerance in the former blend windows. Future runtime foot-lock tests must classify planted feet explicitly and enforce the approximately 2 cm constraint during actual transitions.

No actual character retargeting or runtime crossfade is implemented by this correction. The source-motion retargeting experiment may proceed; final animation gate still requires mesh-level foot contact, transition and gameplay testing, and the missing defensive/reaction assets from the original review.

## Verification

- python tools/prepare_mocap.py — successful regeneration.
- python tools/motion_data_test.py — nine test groups passed.
- python tools/review_test.py — all 21 movements, 13 arcade variants and UI checks passed, no browser errors.

The original reviews remain unchanged.
