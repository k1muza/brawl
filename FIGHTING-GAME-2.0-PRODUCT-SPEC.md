# Fighting Game 2.0 — Product Specification

**Status:** Prioritised for phased development (P0–P3)  
**Date:** 1 December 2026  
**Working title:** Fighting Game 2.0  
**Scope:** Standalone fighting-game prototype, followed by Motion Games integration

## 1. Product vision

Create an accessible, family-friendly arcade fighting game inspired by the physical martial-arts action of Tekken and the responsiveness, expressiveness and tactical depth of Street Fighter.

The game should be immediately enjoyable for children and casual players, while rewarding practice, anticipation, positioning, timing and mastery. A player who learns the game should consistently outperform a player who relies on repeatedly pressing one attack button.

The ambition is a polished independent fighting game, not a feature-for-feature recreation of a major commercial franchise. Use original characters, animations, environments and presentation, with appropriately licensed third-party assets.

## 2. Background and lessons learned

The existing KayKit Brawl and Humanoid Combat Lab prototypes demonstrate local two-player fighting, character selection, skeletal animation, health, rounds, sound, impact feedback, keyboard controls and LAN delivery.

They also expose important limitations:

- Short-limbed KayKit characters lack convincing unarmed striking silhouettes.
- Athletic humanoids improve body proportions, but base models require finished, fully clothed character designs.
- Several current strikes lack convincing preparation, weight transfer, extension and recovery.
- The current front kick and supposed roundhouse look too similar; the latter is not an acceptable authentic roundhouse.
- Increasing hit range or adding particles does not compensate for weak animation.
- Repeated attacks can dominate inexperienced players; stamina and parry experiments are useful but insufficient as the sole basis for strategic depth.
- A technically successful collision test does not establish that an animation looks good or that a fight is fun.

Preserve both prototypes as reference implementations. Develop and evaluate the next version separately before replacing either.

## 3. Audience and experience

Primary audience: children and families playing together, including inexperienced players. Secondary audience: casual competitive players who enjoy learning fighting-game techniques.

Target experience:

- Responsive, readable and exciting exchanges, with clear cause and effect.
- Simple initial controls, with deeper optional combinations and directional inputs.
- Meaningful differences between fighters without a universally superior choice.
- Family-friendly, non-graphic combat and appropriately clothed characters.
- Short matches, quick rematches and enjoyable local competition.
- A game worth playing repeatedly even with only two fighters and one arena.

## 4. Core game loop

Choose a fighter, enter an arena, contest space, anticipate attacks, defend or evade, create an opening, execute a strike or combination, and recover.

Retain a familiar round-based format for the first playable milestone: two players, health bars, a round timer and best-of-three rounds. Allow immediate rematches and fighter changes. Round lengths and damage values are provisional balance parameters, not fixed product requirements.

Support local two-player keyboard play first. The standalone build should also be accessible over the local network for testing. Separate devices acting as controllers and TV display support belong to the later Motion Games integration; merely serving the game on a LAN does not constitute synchronized multiplayer across devices.

## 5. Combat design

The following describes the intended mature combat system. Section 9 assigns each capability to P0–P3 and controls release scope.

### 5.1 Attack variety

The first complete fighting style should include:

- Fast jab and cross; hook and uppercut.
- Front kick, genuine roundhouse kick, side kick and a low sweep.
- At least one committed heavy or spinning attack.
- A launcher and an aerial follow-up or jumping attack.
- A close-range grab or throw with an escape opportunity.
- Distinct light and heavy hit reactions, knockdown, recovery and victory animations.

This is a target move inventory, not a mandatory list of separate buttons. Use intuitive input combinations or directional modifiers where suitable. The initial vertical slice may contain a smaller set, provided it demonstrates meaningful tactical contrasts.

### 5.2 Attack timing and physical credibility

Every move must have intentional startup, active contact and recovery phases. Attack speed, reach, damage, hit level, knockback, hit stun, block stun and cancellation opportunities should support a coherent tactical role.

Track frame data in a testable form at a consistent simulation rate, using 60 Hz as the initial reference. Balance values should be tuned through playtesting.

A strike must visually connect when damage is applied. Collision geometry, animated limbs, character movement and impact feedback should agree. No damage from obviously out-of-range attacks, invisible reach extensions or unexplained automatic target locking.

Heavy attacks should be threatening but punishable if blocked or missed. Faster moves should provide interruption and pressure without creating unavoidable infinite loops.

### 5.3 Defence and counterplay

| Situation | Expected counterplay |
| --- | --- |
| High attack | Standing guard or duck |
| Mid attack | Standing guard; ducking alone should not evade it |
| Low attack | Low guard or appropriate evasion |
| Committed heavy attack | Block or evade, then punish recovery |
| Linear attack | Spacing or sidestep if lateral movement is supported |
| Grab | Timed throw escape or prevention through spacing |
| Aerial approach | Appropriate anti-air attack or defence |

Include standing and crouching guard, evasion, timed parries or equivalent skill-based counters, recovery after knockdown and clearly signalled guard failures where appropriate.

A successful defence should create a meaningful opportunity, not merely delay inevitable damage. Avoid making perfect defence, indefinite blocking or invulnerable dodges dominant strategies.

### 5.4 Combinations and advanced play

Support deliberate attack strings, hit-confirmed follow-ups and limited cancellation windows. Begin with approachable combinations, then expand into launchers, aerial follow-ups and character-specific finishers.

Examples of intended gameplay: jab into cross into roundhouse; low sweep into positional pressure; evade a committed attack and punish with a heavy counter.

Combinations must be readable, responsive and bounded. Use appropriate damage scaling, recovery opportunities and rules preventing infinite stun or inescapable repeated loops.

### 5.5 Anti-spam philosophy

The primary defence against button mashing should be tactical counterplay: spacing, startup disadvantage, recovery vulnerability, guard timing and deliberate follow-ups.

A stamina or guard resource may supplement these mechanics if it improves play. Avoid arbitrary penalties for repeating a legitimate move or forcing players to stop fighting unnecessarily. Revisit the existing repetition surcharge after the frame-data model is working.

Holding an attack button should not automatically repeat attacks unless intentionally supported by a clearly designed accessibility option. Inputs should be buffered predictably without triggering stale attacks unexpectedly.

## 6. Character and animation quality

Begin with two distinct, fully clothed, stylised humanoid fighters with athletic proportions and a shared compatible rig. Use shared animations and modest mechanical differences at P0; fully differentiated styles follow at P1. They should have readable silhouettes, expressive poses and different combat identities. Suggested initial archetypes are a boxing-oriented close-range fighter and a kick-oriented martial artist. Exact character assets and designs remain open.

Each style should have strengths, weaknesses, signature moves and meaningful trade-offs. The first two fighters must be competitive against each other before adding more archetypes, such as a grappler or agile kung fu fighter.

Prioritise genuine martial arts animation sources, compatible humanoid rigs and high-quality retargeting. Investigate freely available mocap and animation libraries, including ACCAD/Open Motion Project, KinemIQ and Quaternius. Verify each asset's actual license, permitted usage, attribution and export availability before integration. Do not assume a preview or free account grants redistribution rights.

### Animation acceptance standard

- Distinct wind-up, strike, follow-through and recovery.
- Convincing torso and hip rotation, weight transfer, balance and foot placement.
- Correct limb extension and consistent character proportions.
- No persistent foot sliding, floating, clipping or accumulated pose distortions.
- Smooth, responsive transitions between stance, movement, attacks and reactions.
- Strong directional hit reactions synchronized with the actual contact moment.
- Visual verification from both player orientations, at normal gameplay speed and in slowed-down playback.

**Roundhouse-specific acceptance:** the supporting foot pivots, the hips rotate, the knee chambers, the striking leg travels along a visibly sweeping arc and the fighter follows through before returning to stance. It must be unmistakably different from the front kick without relying on text labels, particles or damage values.

Aim toward roughly 50–70 useful clips for the first mature fighting style, including movement, transitions, defence and reactions. Clip count is a planning estimate; quality and coverage matter more than quantity.

## 7. Presentation and accessibility

Use a readable side-on combat camera with appropriate framing for movement and strikes. Explore limited 3D lateral movement only if it adds tactical depth without compromising clarity.

Prioritise polished character costumes, lighting, strike silhouettes, animation timing and synchronized hit sounds before expensive arena production. Impact pauses, trails, flashes, directional effects and camera response should communicate attacks without obscuring fighters or becoming excessive. Provide adjustable sound/music levels and reduced screen shake where practical.

Retain clear health, timer and round indicators. Display other resources only when they are meaningful. Provide understandable feedback for blocks, parries, counters, combos, guard breaks and knockdowns.

Include lightweight practice and input guidance in P0; expand to move demonstrations, a more configurable opponent and fuller training tools in P1. Beginners should be able to learn at least one effective defence and counter without reading a lengthy manual.

Keep the visual style and combat suitable for family play: no gore, graphic injuries, sexualized costumes or offensive character content.

## 8. Technical and delivery approach

Preserve the existing arena, audio and input work where useful. Reuse components only when they satisfy the new quality requirements.

Evaluate Three.js with a fixed-step combat simulation and an appropriate animation/retargeting workflow as the initial route. Consider Unity if its animation, retargeting, authoring and tooling benefits outweigh the cost of rebuilding and integrating with the browser/TV experience. The product is not tied to a particular game engine or animation library.

Design combat rules independently enough from rendering and input devices to support future controller types. Keep input latency low, animation timing deterministic where practical, and gameplay stable at ordinary household hardware performance.

Use freely available, legally usable assets and tools initially. Paid assets require explicit approval. Preserve source references, licenses and attribution in the project.

## 9. Product priorities and release gates (P0–P3)

Prioritise features by their contribution to enjoyable combat, implementation and asset feasibility, dependencies and balancing cost. **Reduce breadth before reducing quality.** P0 is the minimum acceptable playable release, not a disposable technical demo. P1 expands its depth; P2 grows the product; P3 contains discretionary, high-risk ambitions. A feature in a later tier must not become a prerequisite for an earlier tier.

The detailed combat and animation targets in sections 5–8 describe the long-term product; the priorities below govern when those requirements become mandatory. Ratings are provisional engineering estimates, not commitments or delivery forecasts.

| Priority | Product outcome | Ambition | Practicality |
| --- | --- | ---: | ---: |
| P0 — Excellent core combat | Two fighters, one arena, credible and tactical fights | 7.5/10 | 8/10 |
| P1 — Deeper arcade fighter | Greater tactical variety, training and solo play | 8/10 | 7.5/10 |
| P2 — Expanded competitive game | More fighting styles, selected advanced mechanics and Motion Games | 8.5/10 | 6.5/10 |
| P3 — Long-term ambitions | Optional high-complexity systems and additional content | 9/10 | 4.5/10 |

### P0 — Excellent core combat (must-have)

| Feature group | Required scope | Value / feasibility |
| --- | --- | --- |
| Characters | Two distinct, fully clothed, athletic humanoids; shared compatible rig and reusable animation library; modest move-set differences rather than two entirely independent animation sets. | High / medium |
| Animation | Convincing stance, footwork, striking, guard, evade, directional hit reactions, knockdown, get-up and victory. Prioritise authentic front and roundhouse kicks as a hard quality gate. | Critical / medium |
| Attacks | Approximately 8–10 visually distinct moves per fighter, mostly shared: jab, cross, hook, uppercut, front kick, roundhouse, low sweep and a committed heavy strike; optional additions only when assets and quality permit. | Critical / medium |
| Movement | Advance, retreat, crouch, dash and backdash or evade; stable spacing, responsive starts/stops and smooth transitions. Side-on combat on a single axis. | Critical / high |
| Combat rules | Fixed-step simulation, startup/active/recovery frames, animation-aligned hitboxes and hurtboxes, high/mid/low attack rules, hit/block stun, knockback, whiff punishment and input buffering. | Critical / high |
| Defence | Standing and crouching guard, appropriate evasion, timed parry or equivalent counter mechanic. Every core move has meaningful counterplay. | Critical / high |
| Combinations | A small set of two- and three-hit strings, limited hit-confirmed cancel windows and damage scaling where needed. No unavoidable loops or indefinite stun. | High / high |
| Anti-spam | Natural punish opportunities and predictable input rules; stamina only if playtests establish a benefit. No arbitrary repeat surcharge as a substitute for frame balance. | Critical / high |
| Match flow | Local two-player keyboard play, character selection, one polished arena, round timer, health, best-of-three rounds, quick rematch and clear move/control guidance. | High / high |
| Presentation | Synchronized impact sounds, readable effects, restrained hitstop and camera response, coherent costumes and lighting, sound/music controls. Reuse suitable existing assets. | High / high |
| Training and QA | Lightweight practice mode with stationary/guarding/scripted opponent, reset position, move guidance and developer timing/contact diagnostics. Automated and visual regression tests. | High / high |
| Delivery | Stable standalone browser build accessible on the LAN; no cross-device multiplayer requirement. Asset provenance, license and attribution records. | High / high |

**P0 implementation order:** (1) prove that two clothed compatible characters and the essential animation clips can actually be obtained and retargeted at zero cost; (2) review strikes, especially the roundhouse, and locomotion in a minimal combat lab; (3) implement the frame-based combat vertical slice; (4) tune defence, spacing and combinations against scripted spam; (5) polish presentation and conduct family playtests.

**P0 exit gate:** all P0 features work on both fighters and both orientations; attacks are readable, physical contact is credible, the roundhouse is plainly distinct from the front kick, and a skilled player can punish predictable attacks. No critical animation, combat, performance or asset-loading defects. Test on actual target devices and complete the roughly twenty-minute family playtest described in section 10. Target at least 8/10 in animation, responsiveness, strategic depth and presentation; character differentiation should be clear but may remain modest until P1. If a required quality asset is unavailable, change the sourcing or authoring approach, not the acceptance standard.

### P1 — Deeper arcade fighter (high-value next)

- Refine two initial fighters into clearly different boxing-oriented and kick-oriented styles, with signature techniques, differentiated range, speed and recovery. Expand toward 12–16 quality moves per style as animation availability permits.
- Add selected high-value moves such as a side kick, spinning kick, counter-specific strike and jumping attack; expand deliberate combinations, feints and recovery options. Evaluate each independently.
- Improve locomotion and transitions, including more expressive footwork and fluid links between movement and attacks.
- Add single-player CPU opponents with beginner, intermediate and advanced decision-making, respecting the same rules and reaction limits as human players. No hidden health or damage advantages.
- Add a fuller training mode with move demonstrations, practice scenarios, configurable behaviour and readable timing feedback.
- Improve controller accessibility with gamepad support and remappable controls; add input guidance suited to children.
- Add a second arena or limited visual variants only when they do not distract from animation and balance.
- Introduce distinctive audiovisual feedback for signature moves, counters, knockdowns and dramatic round conclusions without interrupting competitive play.

**P1 exit gate:** both fighting styles have viable strengths and counters, AI provides useful practice and enjoyable solo matches, new moves meet the same P0 quality criteria, and P0 regression tests still pass. Prioritise refinements to existing moves over increasing clip count.

### P2 — Expanded competitive game (conditional on P0/P1 success)

- Expand gradually to four fighters with genuinely distinct styles and roughly three polished arenas. Explore additional disciplines such as karate, Muay Thai or kung fu using available quality assets.
- Add limited launchers and aerial follow-ups with bounded juggle rules and recovery opportunities.
- Introduce basic throws with synchronized paired animations and an accessible escape mechanic only after paired-animation feasibility is proven.
- Evaluate sidestepping or constrained lateral movement in an isolated experiment. Keep side-on movement if lateral play reduces readability or requires excessive animation and collision work.
- Expand CPU behavioural profiles, training scenarios, signature moves and optional dramatic finishers.
- Integrate the accepted standalone experience into Motion Games. Provide touch controls first, validate phone-to-TV networking and recovery, and assess a simplified motion-control mode separately. Retain full keyboard/gamepad combat depth; do not force all competitive moves into motion gestures.

**P2 exit gate:** each added style is individually validated and balanced against the existing roster; advanced moves have dependable counterplay; controller/TV tests pass before claiming Motion Games integration. Failed experimental mechanics may be deferred without blocking unrelated P2 features.

### P3 — Long-term ambitions (optional / high risk)

- Expand to six to eight distinct disciplines, potentially including a grappler, and five or more arenas, subject to sustainable asset and balancing capacity.
- Advanced grappling, chained throws, elaborate aerial juggling, wall interactions, full lateral 3D movement and richer cinematic finishers.
- Elaborate arena interaction or destruction, extensive special attacks and wider content variety only if they materially improve gameplay.
- Consider remote competitive multiplayer, additional modes and a larger roster only after assessing synchronization, maintenance and playtesting costs. Story campaigns and ranked matchmaking are not committed deliverables.

**P3 admission gate:** demonstrate incremental gameplay value, suitable legally usable assets, stable performance, an achievable balancing/test plan and explicit approval before major investment. These are possible directions, not a mandatory backlog.

### Scope governance

P0–P3 supersede the original A–F milestone sequence as the controlling feature priorities. Work within each tier may proceed in parallel when dependencies allow, but no P1–P3 feature may compromise P0 quality, delay its essential combat loop or mask unresolved animation defects.

Use an asset-first feasibility check for each new technique or fighter. Prefer a small set of excellent assets, shared rigs, reusable animations and proven mechanics over custom systems with uncertain results. Paid assets require approval. Re-evaluate engine choice only when a concrete blocker demonstrates that changing engines is likely to improve the outcome.

Review each proposed addition for gameplay value, expected quality, effort, dependency risk and testability. A lower-priority feature can move forward only if it helps an earlier quality gate without expanding the release's risk. Do not interpret priority as permission to lower visual or mechanical standards.

## 10. Acceptance and evaluation

The P0 production candidate must demonstrate the following for its implemented feature set. Later priorities must preserve these standards and meet their own exit gates:

- Both fighters can execute every implemented move from their documented controls.
- Authentic front and roundhouse kicks are visually distinguishable from both orientations at normal speed.
- Hit, block, parry, whiff, counter, recovery and relevant combination outcomes are reproducible in automated tests and visually credible in the game.
- No unavoidable single-button loop, indefinite stun, permanent guard or exploitable invulnerability.
- A strategic player has repeatable counterplay against fixed jab, heavy-attack and kick-spam patterns. Test with a deterministic scripted opponent first, then human players; do not use scripted wins as proof of final balance.
- Beginners can learn useful attacks and defence quickly, while experienced players can demonstrate a meaningful skill advantage.
- A family playtest with two fighters and one arena remains engaging over a roughly twenty-minute session, with voluntary rematches and feedback on fairness, responsiveness and enjoyment.
- Stable rendering and input on the intended test devices, with a documented performance baseline. Aim for 60 FPS on target hardware; measure actual device performance rather than assuming it.
- No broken asset loads or uncaught browser errors in the release candidate.

Review quality in five areas: animation, responsiveness, strategic depth, character differentiation and presentation. Use a consistent 10-point rubric, with an initial aspiration of 8/10 or higher in animation, responsiveness, strategic depth and presentation, clear initial character differentiation and no critical defects. Target 8/10 or higher in character differentiation from P1. Human review remains essential; a numeric score alone does not authorize release.

## 11. Scope exclusions and open decisions

Not required for the first vertical slice: large roster, story campaign, ranked online matchmaking, commercial-quality cinematic sequences, destructive arenas, elaborate projectiles or a full recreation of Tekken's or Street Fighter's move systems.

Open decisions: final product name, character art direction and exact asset packs; 2.5D versus lateral 3D combat; whether stamina remains in the final rules; game engine choice after animation proof; final controller mappings and mobile motion gestures.

No production code changes are authorized by this document alone. Implementation decisions should be guided by the product outcomes and validated through the priority gates.
