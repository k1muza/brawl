# P0 character feasibility — first mesh retargeting checkpoint

## Scope and candidate screening

No previous KayKit or Quaternius character assets, arenas or game code were imported. The existing ACCAD motion library and target frame data are unchanged.

- Grab3D Man Base Mesh / Woman Base Mesh: author-published CC0, neutral athletic clothes, common 24-joint naming, 262,348 and 300,000 mesh faces. The asset site discloses AI-generated base geometry cleaned up in Blender. Chosen as matched technical benchmarks only, not approved art direction. https://grab3d.com/models/characters/man-base-character/ and https://grab3d.com/models/characters/woman-base-character/
- Attractor Mechanic (VideoIntoBlenderModel contributors): downloaded rigged FBX, publisher licence metadata CC0, 28,607 vertices and 63,995 polygons. Inspected import; nonmatching Y-up centimetre-scale rig with extra finger/twist joints needs its own normalization and retarget mapping. No retarget yet. https://github.com/s0ck3t/VideoIntoBlenderModel/blob/main/assets/licences.json
- MPFB/MakeHuman and 3d-gen: plausible free configurable character creation alternatives; not installed or tested. No final asset choice made.

## Reproduction

1. python tools/prepare_mocap.py
2. python tools/fetch_character_candidates.py (SHA-256 checked models and pinned Three.js 0.180.0; source files excluded from Git)
3. blender -b -t 2 -P tools/inspect_characters.py
4. blender -b -t 2 -P tools/retarget_character.py -- male
5. blender -b -t 2 -P tools/retarget_character.py -- female
6. python tools/serve_lab.py
7. python tools/character_review_test.py (Playwright Chromium installed).

Review page: /character-lab.html. Source and derived files are excluded from Git. Blender outputs are in reference/characters/*-retarget.blend; browser outputs lab/characters/{male,female}.glb. The original Blender project is untouched. All processing was done in separate background Blender instances.

## Implementation and validation

Experimental direction-based retarget uses hip/chest basis rotations, parent-relative limb aiming, source root displacement scaled by target leg length, and a constant grounding offset per rig. It does not solve axial twist, hand articulation or IK. Nine named clips per rig: stance, jab, cross, front, roundhouse, highGuard, lowGuard, crouch, recoverStance. Exact 60 Hz exported duration with first key at zero verified for all 18 clips. Browser loaded both textured meshes and all nine clips; no JS exceptions. Front and roundhouse contact poses inspected from browser screenshots and visibly distinct.

## Gate result: prototype only

The candidate models are not final fighter designs. Neutral outfits, heavy geometry, visible distortion in some limbs/hips and foot orientation require improvement. Sampled target toe-base minima are about -13 mm on male roundhouse and -12 mm on male cross; the female cross is about -10 mm. These measurements sample only selected poses, not exhaustive mesh-floor clearance. No per-frame grounding correction applied to hide the issue. Directional retargeting does not establish correct wrist/ankle twist or fist closure. GLB export warns about multiple texture samplers, and the screenshots show material/texture imperfections. Browser test uses software WebGL; no 60 FPS claim. No actual combat logic or additional motion clips were implemented.

Next: select/refine a coherent fighter art direction, evaluate lighter matched rigs or customizable models, add anatomical twist constraints and hand poses, and implement contact-aware foot lock. Retarget remaining motions only once these gates are satisfactory. P0 not approved.
