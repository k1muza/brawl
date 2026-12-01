# P0 — Clean-slate asset validation
Status: source motion acquired; arcade timing pass implemented; character retargeting and quality gate pending.

## Independent project
This checkout is separate from kaykit-brawl. No previous game code, models, animation assets or arena have been imported. The earlier prototypes are not architectural constraints.

## Motion source
Open Motion Project by ACCAD / The Ohio State University, CC BY 3.0.
Source page: https://accad.ohio-state.edu/research/motion-lab/mocap-system-and-data
Archive: https://accad.ohio-state.edu/sites/accad.osu.edu/files/Male2_bvh.zip
SHA-256: f30dc56f8557d4b9f1bd6b8b0c4218c076471de0a9c1a20f3bc4a8b776cc14b1
149 BVH files; 21 selected for a first motion comparison. Conversion calculates forward kinematics, scales centimetres to metres, normalizes initial horizontal position and orientation, and preserves motion/root travel. Joint positions only; no motion is synthesized. Derived review samples are also attributed under CC BY 3.0: https://creativecommons.org/licenses/by/3.0/

## Review tool
Run python tools/prepare_mocap.py after downloading the archive to reference/accad/Male2_bvh.zip. Serve the lab directory using python tools/serve_lab.py (binds to loopback by default). Compare two source takes with synchronized phase, multiple camera views, scrub, slow motion and foot trajectories. Source motions require trimming, stance alignment and retargeting before they are game-ready.

## Character candidate evaluation
No final character or renderer selected. Independently assess clothed, athletic, stylized options: 100Avatars CC0 (https://github.com/PolygonalMind/100Avatars), MakeHuman-derived 3d-gen (https://github.com/TuriaArt/3d-gen-TU), and free licensed rigged characters from Mixamo (https://www.mixamo.com/; account and redistribution terms require review). Quaternius outfits may be evaluated but are not the default. Reject short-limbed or visually incoherent candidates. Check rights, actual download, rig topology, costume suitability, shoulder/hip/knee deformation and performance before selection.

## Next gate
Two clothed character candidates, one compatible rig path, retarget front and roundhouse, jab/cross and fighting stance. Inspect playback and transitions visually at game scale and from both sides. Source archive lacks a clearly labeled low sweep and complete hit/knockdown set; locate legally usable clips separately. Do not claim P0 completion based on source motion playback. Combat engine, polished arena and family playtest remain unimplemented.

## Arcade energy pass
Original capture takes remain unchanged. Nine attack variants now trim preparation/idle footage, preserve chamber and strike landmarks, independently accelerate attack and recovery, and resample at approximately 60 Hz using spherical direction interpolation and fixed segment lengths. The reviewer supports original versus arcade variants, real-time or matched-phase playback, speed controls and contact-landmark markers. No synthetic impacts, limb-length exaggeration or procedural kick replacement. The retimed motions are candidates for playtesting, not approved combat frame data.

| Motion | Raw take | Arcade candidate |
| --- | ---: | ---: |
| Jab | 3.33 s | 0.39 s |
| Cross | 2.43 s | 0.49 s |
| Hook | 2.57 s | 0.59 s |
| Uppercut | 2.47 s | 0.54 s |
| Front kick | 2.30 s | 0.62 s |
| Roundhouse | 1.80 s | 0.71 s |
| Body roundhouse | 2.73 s | 0.72 s |
| Side kick | 1.97 s | 0.73 s |
| Spinning back kick | 2.73 s | 0.91 s |

Run python tools/prepare_mocap.py to regenerate originals and arcade variants; python tools/tune_arcade_motion.py regenerates only the variants. Peak speeds are calculated from captured joint displacements, not physical impact forces. Further pose/weight-transfer exaggeration, guard transitions, actual mesh deformation and opponent reactions require separate visual review.

## Motion library interface
The reviewer now exposes all 21 movements in grouped, searchable one-click buttons, with an arcade-only filter. Apply a movement to both panels (default), left or right independently. Each panel has original/arcade timing buttons, with unavailable arcade variants disabled and the preferred timing restored when selecting a supported move. Quick actions compare versions, swap panels and navigate the filtered movement list. Playback restarts on selection. The desktop library scrolls independently of the comparison panels.
