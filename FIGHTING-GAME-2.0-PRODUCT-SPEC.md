# Fighting Game 2.0 — Product Specification

**Status:** Proposed for development  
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

Begin with two distinct, fully clothed, stylised humanoid fighters with athletic proportions. They should have readable silhouettes, expressive poses and different combat identities. Suggested initial archetypes are a boxing-oriented close-range fighter and a kick-oriented martial artist. Exact character assets and designs remain open.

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

Include a training or practice mode with input guidance, move demonstrations, a configurable opponent and optional frame/hitbox diagnostics. Beginners should be able to learn at least one effective defence and counter without reading a lengthy manual.

Keep the visual style and combat suitable for family play: no gore, graphic injuries, sexualized costumes or offensive character content.

## 8. Technical and delivery approach

Preserve the existing arena, audio and input work where useful. Reuse components only when they satisfy the new quality requirements.

Evaluate Three.js with a fixed-step combat simulation and an appropriate animation/retargeting workflow as the initial route. Consider Unity if its animation, retargeting, authoring and tooling benefits outweigh the cost of rebuilding and integrating with the browser/TV experience. The product is not tied to a particular game engine or animation library.

Design combat rules independently enough from rendering and input devices to support future controller types. Keep input latency low, animation timing deterministic where practical, and gameplay stable at ordinary household hardware performance.

Use freely available, legally usable assets and tools initially. Paid assets require explicit approval. Preserve source references, licenses and attribution in the project.

## 9. Development milestones

| Milestone | Deliverable and exit condition |
| --- | --- |
| A — Animation proof | Two clothed humanoids, credible stance, movement, jab/cross, front kick and genuine roundhouse; review actual in-engine animations before progressing. |
| B — Combat vertical slice | Two fighters, one arena, responsive frame-based attacks, hit/guard reactions, spacing, defence and recovery; demonstrate a reliable punish against predictable attack spam. |
| C — Tactical expansion | High/mid/low attacks, combinations, launchers, knockdowns, throws/escapes and clear training feedback; no infinite loops. |
| D — Distinct fighting styles | Two different balanced move sets, signature techniques and recognizable silhouettes. |
| E — Presentation and playtesting | Finished outfits, polished effects/audio, accessible controls, performance checks, iterative family playtests and quick rematches. |
| F — Motion Games | Integrate only after the standalone game is accepted; validate controller responsiveness, local networking, TV rendering and device recovery. |

Milestones are quality gates, not fixed schedules. Do not expand the roster or invest in multiple arenas before the combat vertical slice proves enjoyable.

## 10. Acceptance and evaluation

The initial production candidate must demonstrate:

- Both fighters can execute every implemented move from their documented controls.
- Authentic front and roundhouse kicks are visually distinguishable from both orientations at normal speed.
- Hit, block, parry, whiff, counter, recovery and relevant combination outcomes are reproducible in automated tests and visually credible in the game.
- No unavoidable single-button loop, indefinite stun, permanent guard or exploitable invulnerability.
- A strategic player has repeatable counterplay against fixed jab, heavy-attack and kick-spam patterns. Test with a deterministic scripted opponent first, then human players; do not use scripted wins as proof of final balance.
- Beginners can learn useful attacks and defence quickly, while experienced players can demonstrate a meaningful skill advantage.
- A family playtest with two fighters and one arena remains engaging over a roughly twenty-minute session, with voluntary rematches and feedback on fairness, responsiveness and enjoyment.
- Stable rendering and input on the intended test devices, with a documented performance baseline. Aim for 60 FPS on target hardware; measure actual device performance rather than assuming it.
- No broken asset loads or uncaught browser errors in the release candidate.

Review quality in five areas: animation, responsiveness, strategic depth, character differentiation and presentation. Use a consistent 10-point rubric, with an initial aspiration of 8/10 or higher in each area and no critical defects. Human review remains essential; a numeric score alone does not authorize release.

## 11. Scope exclusions and open decisions

Not required for the first vertical slice: large roster, story campaign, ranked online matchmaking, commercial-quality cinematic sequences, destructive arenas, elaborate projectiles or a full recreation of Tekken's or Street Fighter's move systems.

Open decisions: final product name, character art direction and exact asset packs; 2.5D versus lateral 3D combat; whether stamina remains in the final rules; game engine choice after animation proof; final controller mappings and mobile motion gestures.

No production code changes are authorized by this document alone. Implementation decisions should be guided by the product outcomes and validated through the milestone gates.
