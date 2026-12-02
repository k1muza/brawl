# Response to frame-data targets review — 2 December 2026

Reviewed [frame-data targets](2026-12-02-frame-data-targets.md) against the current checkout. The original review is preserved.

## Implementation

All nine attack candidates now fit the checked-in target ranges without changing the target JSON. Chose the upper end of startup ranges where practical to preserve mocap readability, and selected distinct actionable recovery durations. The front kick starts at source frame 10 rather than 6, trimming setup while retaining the knee chamber, step-in, original contact frame 22 and root motion. Front-kick startup compression is 1.60x; the strike rate was rebalanced to reduce peak foot speed from 19.23 m/s in the first retime trial to 16.60 m/s. The roundhouse retains G8, its source contact and original foot pivot/sweep. The existing unbridged source-pose policy and exact 60 Hz sampling remain unchanged.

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

Startup uses i = contactTick + 1. Actionable recovery is candidate metadata, not a working cancel mechanic. The source-based compression limit is an average startup bound, not a per-joint instantaneous speed guarantee. Peak limb velocity is not impact force.

## Visual and regression checks

The lab displays startup and actionable recovery. Captured and inspected a browser filmstrip of front and roundhouse at selected exact simulation ticks, including chamber, contact and follow-through. The distinction remains apparent. Also exercised 1x playback in the browser; this is not a human normal-speed animation approval or mesh-level inspection.

The original frame target gate failed 12 subcases before retiming (8 startup and 4 recovery). After retiming: all 5 target test groups, all 9 motion-data groups and browser regression pass. The test targets were not relaxed.

## Remaining gate

Runtime contact-aware transitions and cancellation rules, source foot sliding (especially the front kick step-in), character rig retargeting, actual normal-speed mesh review, hitbox active frames, hit/block stun, advantage, hit reactions, knockdown, get-up and crouching guard remain outstanding. Do not treat frame target conformance as proof of gameplay balance or P0 completion.
