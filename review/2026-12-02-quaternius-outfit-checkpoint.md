# Quaternius clothed fighter checkpoint

The user elected to reconsider the original CC0 Universal Base Characters superhero pair because of their athletic anatomy. No previous game code or prior animation assets were imported. Current ACCAD arcade motions and frame data remain unchanged.

Atlas: navy/ember fitted shirt, graphite trousers, wrist wraps, footwear treatment, buzzed hairstyle. Nova: teal/gold fitted shirt, graphite trousers, wrist wraps, footwear treatment, bun hairstyle. Both retain original muscular bases and 65-joint skeletal structure. Original hairstyle resources from the same pack are attached to the target rig. Clothing is a prototype: precisely cut, material-assigned and moderately reshaped original weighted surface, rather than separately modelled loose garments. Boots are fitted surface treatments rather than finished footwear meshes. Source pack licence CC0, checksum fdbf1804c90dfc1ea03e992bff7da2dfd1a79318e13270a660180f9308455f40. Source: https://quaternius.com/packs/universalbasecharacters.html ; use the included licence text. Source and generated GLBs remain ignored.

## Build
1. python tools/prepare_mocap.py
2. python tools/prepare_quaternius.py [optional path to the original Standard archive]
3. python tools/fetch_character_candidates.py (provides pinned Three.js and old comparison candidates)
4. blender -b -t 2 -P tools/quaternius_outfit.py -- male
5. blender -b -t 2 -P tools/quaternius_outfit.py -- female
6. python tools/serve_lab.py
7. python tools/quaternius_review_test.py (Playwright Chromium)

Browser: /character-lab.html (all 21 moves); previous Grab3D lab remains /character-benchmark.html. Packed Blender checkpoints reference/quaternius/{male,female}-outfit.blend.

## Results
Both GLBs contain 21 exact-duration animations with tick zero origin, validated across all 42 clips. Browser playback and selection checks pass without JS exceptions; screenshot inspection of stance and roundhouse was performed. Render triangle counts including 64-triangle floor: 19,364 and 22,340 versus 262,412 and 300,064 for the earlier benchmarks. No actual 60 FPS benchmark performed.

## Limitations
Costume detail and silhouette are not production quality. Fitted mesh topology remains visible in some contours; knee and hip deformation, wrists and feet need refinement. Approximate static fist curls and a capped head tilt are artistic retarget choices, not a full anatomical twist solver. Runtime transitions/foot locks are not implemented; sampled minimum ball-joint heights in first-pass exports include male victory about -6 mm and female victory about -12 mm. These are joint samples, not an exhaustive skin/sole clearance check. Blender exports with four highest skin influences and notes multiple shader samplers; review deformation in the actual exported meshes. No independent mesh-floor acceptance, collision, normal-speed human approval, or final P0 gate claimed.
