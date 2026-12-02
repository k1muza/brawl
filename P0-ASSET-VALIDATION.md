# P0 — Clean-slate asset validation
Status: source motion acquired; arcade timing pass implemented; character retargeting and quality gate pending.

## Independent project
This checkout is separate from kaykit-brawl. No previous game code, models, animation assets or arena have been imported. The earlier prototypes are not architectural constraints.

## Motion source
Open Motion Project by ACCAD / The Ohio State University, CC BY 3.0.
Source page: https://accad.ohio-state.edu/research/motion-lab/mocap-system-and-data
Archive: https://accad.ohio-state.edu/sites/accad.osu.edu/files/Male2_bvh.zip
SHA-256: f30dc56f8557d4b9f1bd6b8b0c4218c076471de0a9c1a20f3bc4a8b776cc14b1
149 BVH files; 21 review movements (20 distinct source takes, one reversed squat transition). Conversion calculates forward kinematics, scales centimetres to metres, normalizes initial horizontal position and orientation, and preserves motion/root travel. Source joint positions retain captured motion except the explicitly reversed squat transition. Arcade variants are derived candidates. Derived review samples are also attributed under CC BY 3.0: https://creativecommons.org/licenses/by/3.0/

## Review tool
Run python tools/prepare_mocap.py after downloading the archive to reference/accad/Male2_bvh.zip. Serve the lab directory using python tools/serve_lab.py (binds to loopback by default). Compare two source takes with synchronized phase, multiple camera views, scrub, slow motion and foot trajectories. Source motions require trimming, stance alignment and retargeting before they are game-ready.

## Character candidate evaluation
No final character or renderer selected. Independently assess clothed, athletic, stylized options: 100Avatars CC0 (https://github.com/PolygonalMind/100Avatars), MakeHuman-derived 3d-gen (https://github.com/TuriaArt/3d-gen-TU), and free licensed rigged characters from Mixamo (https://www.mixamo.com/; account and redistribution terms require review). Quaternius outfits may be evaluated but are not the default. Reject short-limbed or visually incoherent candidates. Check rights, actual download, rig topology, costume suitability, shoulder/hip/knee deformation and performance before selection.

## Next gate
Two clothed character candidates, one compatible rig path, retarget front and roundhouse, jab/cross and fighting stance. Inspect playback and transitions visually at game scale and from both sides. Source archive lacks a clearly labeled low sweep and complete hit/knockdown set; locate legally usable clips separately. Do not claim P0 completion based on source motion playback. Combat engine, polished arena and family playtest remain unimplemented.

## Arcade timing and stance pass (2 December review)
The nine attack variants use a common right-foot-leading stance. The initial hip-relative heading is rotated by the measured Advance direction (53.158 degrees). The four mismatched takes were replaced by E2_JabRight, E3_CrossLeft, G8_RoundhouseLeft and G14_RoundhouseBodyLeft. Contact is the first sample reaching 95% of the maximum forward displacement relative to the initial striking-limb position within an explicitly selected strike window. PCHIP time warping is monotone and continuously differentiable at timing landmarks; all arcade samples use exact 1/60 s intervals. The follow-up review showed that baked stance bridges introduced foot skating and penetration. They have been removed. Attacks retain unbridged source poses and are re-origined horizontally at tick zero. Endpoint mean root-relative pose error is now tested against 0.10 m without forcing a match. Contact-aware, foot-locked runtime transitions are required before gameplay integration.

| Motion | Raw take | Contact tick | Total ticks |
| --- | ---: | ---: | ---: |
| Jab | 2.83 s | 10 | 38 |
| Cross | 3.27 s | 14 | 46 |
| Hook | 2.57 s | 24 | 54 |
| Uppercut | 2.47 s | 17 | 48 |
| Step-in front kick | 2.30 s | 21 | 50 |
| Roundhouse | 2.57 s | 27 | 66 |
| Body roundhouse | 2.73 s | 24 | 56 |
| Side kick | 1.97 s | 24 | 59 |
| Spinning back kick | 2.73 s | 34 | 69 |

These timings prioritize readable anticipation, sensible limb velocity and committed heavy-attack recovery over the previous speed targets. They remain candidate timings, not final competitive frame data. Actual collision windows, damage, lateral reach and punishability must be validated with the combat engine. Swept collision will be needed for fast limbs.

Advance, retreat, dash and backdash now also have cropped single-step candidates (0.60, 0.67, 0.38 and 0.42 s respectively). These are not yet seamless, foot-locked locomotion loops. The source squat recovery is the reversed compatible squat take, not the misaligned D13 take. The standing low block and deep squat are marked as source studies, not gameplay crouching guard.

Run python tools/prepare_mocap.py to regenerate source and arcade variants, python tools/motion_data_test.py for motion regressions, and python tools/review_test.py for browser checks against a running lab. The reviewer now has 13 arcade variants, including four footwork candidates.

## Motion library interface
The reviewer now exposes all 21 review movements in grouped, searchable one-click buttons, with an arcade-only filter. Apply a movement to both panels (default), left or right independently. Each panel has original/arcade timing buttons, with unavailable arcade variants disabled and the preferred timing restored when selecting a supported move. Quick actions compare versions, swap panels and navigate the filtered movement list. Playback restarts on selection. The desktop library scrolls independently of the comparison panels.

## Follow-up correction
Nine attack clips preserve their captured foot motion through the former bridge windows. Worst toe penetration in those windows is approximately 2.4 mm, versus up to 5 cm in the baked bridge. This eliminates bridge-induced skating, not pre-existing captured stepping/sliding. Runtime foot lock and crossfade evaluation remain mandatory. Candidate actionable ticks distinguish recovery from the cosmetic animation tail: jab 22, cross 30, hook 45, uppercut 36, front 43, roundhouse 52, body roundhouse 47, side 49, spin 61. These are metadata for future combat rules, not an implemented cancel system. The footwork loop-pose error baseline is 1.65–4.50 cm; velocity continuity and planted-foot contacts remain unvalidated.

## Current provisional frame data (supersedes earlier timing tables)

| Move | Startup | Actionable recovery (ticks) | Total ticks | Startup compression | Peak limb m/s |
|---|---:|---:|---:|---:|---:|
| jab | i11 | 12 | 38 | 1.40x | 7.42 |
| cross | i13 | 16 | 44 | 1.50x | 10.88 |
| uppercut | i16 | 20 | 46 | 1.60x | 14.95 |
| front | i16 | 19 | 44 | 1.60x | 16.60 |
| side | i20 | 24 | 54 | 1.37x | 10.34 |
| hook | i22 | 26 | 51 | 1.62x | 14.07 |
| roundhouse | i22 | 26 | 60 | 1.62x | 14.15 |
| bodyRoundhouse | i22 | 26 | 53 | 1.52x | 12.92 |
| spin | i30 | 30 | 64 | 1.45x | 12.18 |

All target ranges from tools/frame_targets.json are met; see review/2026-12-02-frame-data-targets-response.md. Run python tools/frame_target_test.py after regeneration. Earlier timing values are historical.

## Defensive and transition candidates — 2 December 2026

All 21 review movements now have original and arcade variants; the original source data is unchanged. Nine attacks and four footwork candidates retain their existing timing. Eight new candidates are generated by tools/defensive_motion.py through the existing preparation pipeline.

| Movement | Entry / pose tick | Preview duration | Derivation |
|---|---:|---:|---|
| Fighting bounce | — | 1.00 s | Reversible captured weight shift, exact closed pose and horizontal root position |
| High guard | 6 | 0.75 s | Captured high-block arm chains on stationary ready stance, 30-tick hold, 9-tick release |
| Crouching low guard | 8 | 0.80 s | Captured shallow crouch, rear high guard and lead low block, 30-tick hold, 10-tick release |
| Duck | 8 | 0.367 s | Reversible captured pre-step duck, 3-tick hold and 11-tick return |
| Evade | 8 | 0.40 s | Cropped captured upper-body slip |
| Shallow crouch | 8 | 0.133 s | Pre-step duck body with captured ready arm chains; endpoint is a hold pose |
| Return to stance | 10 | 0.167 s | Reverse shallow crouch, endpoint matches ready pose |
| Victory | — | 3.50 s | Cropped captured celebration |

The original deep squat and standing low block remain available in the Original pane; the corresponding Arcade versions are explicitly composed candidates, not equivalent raw takes. Arm-chain directions are transformed into the destination torso basis with preserved segment lengths. No stance-blending changes are baked into leg motion. The high guard leaves feet stationary; the crouching candidates retain their captured lower-body paths. The bounce is a reversible weight shift, not a validated natural full bounce cycle. The hold/release controls pause at the chosen guard pose and play its release; the shallow crouch is released via the separate return-to-stance movement. All 21 variants are review assets, not production-ready gameplay states.

Run python tools/prepare_mocap.py to regenerate data; python tools/frame_target_test.py, python tools/motion_data_test.py, python tools/defensive_motion_test.py and python tools/review_test.py to verify. Guard effectiveness, vulnerable frames, attack-height interactions, collision, runtime foot-lock, hit reactions, low sweep, knockdown, get-up, character-mesh clearance and normal-speed playtesting remain outstanding.

## Character feasibility checkpoint

Two matched clothed base meshes were experimentally retargeted to nine existing motions and exported to the character review lab. See review/2026-12-02-character-feasibility.md for provenance, reproduction and limitations. The final character choice and mesh-level quality gate remain open.

## Quaternius fighter reconsideration

Atlas and Nova now have fitted prototype outfits and 21 retargeted arcade motions each. See review/2026-12-02-quaternius-outfit-checkpoint.md. The older character benchmark is retained.

## Original-body baseline

Original body geometry and weights are preserved with separate garment meshes; native and experimental anatomical retarget labs are available. Five ACCAD candidate motions remain unapproved. See review/2026-12-02-original-rig-baseline.md.
