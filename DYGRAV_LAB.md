# DyGRAV Lab Methodology

The lab is a deterministic educational simulator inspired by the published DyGRAV architecture. It uses a synthetic indoor environment, curated instructions, and a rule-based surrogate. It does not execute or benchmark the original trained model. The article and its figures remain the sources for empirical claims.

Primary source: Chaudhary et al. (2026), [DyGRAV: Dynamic Grounding and Relational Reasoning for Vision–Language Navigation](https://doi.org/10.3390/info17101030), *Information* 17(10), 1030. The article is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The publisher PDF in the local research archive matched the version of record by DOI, pagination, and benchmark values. No local checkpoints, unpublished results, or original model implementation are distributed with the lab. The paper’s Data Availability Statement directs requests for those materials to the corresponding author.

## Feature-to-Paper Mapping

| Lab feature | Paper reference | Interpretation |
| --- | --- | --- |
| Curated instructions and four scenarios | §3.1, §3.7, Figure 4 | Explicit descriptors, landmark clauses, and relations stand in for tokenized phrase spans. The compositional scenario is inspired by the published couch, bowl, dining table, and window example. Episode outcomes are independently simulated. |
| First-person observation | §3.1 and Figure 1 | The synthetic floor plan and known viewpoints supply current observations in place of Matterport3D panoramic images. In `environment.ts`, proposal bounds are estimated with a perspective camera and objects are filtered by the view frustum, visibility distance, center-ray wall tests, and coarse opaque furniture bounds. The overview is a visitor aid. The policy scores current observations and adjacent actions. |
| First-person rendering and crops | §3.1, Algorithm 1, Figure 4 | Original low-poly room geometry is perspective-projected into SVG, with near-plane clipping and depth sorting. Candidate overlays and crops use the visible objects' projected mesh bounds. The SVG is the only rendering path and works without WebGL. |
| Backbone and action candidates | §3.1 and §3.6 | Deterministic instruction-conditioned scoring stands in for learned backbone logits and phrase-region alignments. Recorded trajectories show actions actually taken. |
| Uncertainty, threshold, and cooldown | §3.2, Eqs. 1–6 | The simulator exposes entropy, top-two separation, affine rescaling, fused uncertainty, EMA, hysteresis, and cooldown. Coefficients and thresholds are illustrative. |
| Simulated contextual querying | §3.3, Algorithm 1, Eqs. 7–9 | Synthetic attribute evidence stands in for image and text embedding similarity. The browser uses normalized expert scores and a convex blend to make evidence redistribution inspectable. |
| Incremental scene graph | §3.4, Algorithm 2 | The graph grows from observations, uses object identity for matching, bounds memory to 12 nodes, and expires stale evidence after a five-step TTL. Synthetic geometry stands in for learned relation classification. |
| Budget and expert eligibility | §3.5 and Figure 1 | A deterministic utility rule stands in for the learned gate. The budget uses illustrative compute units and can hard-block further expert calls. Backbone execution continues and can exceed the initial episode allowance. |
| Fusion, execution, and replay | §3.6 and Figure 1 | The simulator re-ranks actions from the evidence available at that step. Replay and the decision trace expose recorded state. |
| Comparison modes | §4.8, Table 4 | VLM-only, IRSG-only, and full are inspired by the paper's ablation conditions. Fast Path Only is an additional teaching mode. All simulator comparisons use the same scenario and starting seed. |
| Published results | §3.8, §4.2–4.4, §4.8, Tables 1–4 | The results section reports publisher table values separately from synthetic episode summaries. |

## Interpretation Details

Equation 2 defines its gap as the runner-up minus the best score, so it is nonpositive. Figure 4 describes the corresponding positive separation as 0.04. Converting the signed gap to a [0, 1] ambiguity score uses an affine rescaling, with a tie becoming most ambiguous. The paper learns its calibration and dynamic fusion coefficients. The lab uses demonstrative settings.

In `episode.ts`, uncertainty uses 0.62 × normalized entropy plus 0.38 × (1 + signed gap). The EMA retains 0.22 of the previous value. The synthetic center threshold is 0.63, with a hysteresis half-width of 0.06 and a two-step cooldown. Candidate evidence blends backbone alignments with normalized contextual and relation scores. The fusion weight ranges from 0.52 to 0.64 as a function of the remaining quota.

The gate charges 4 units per backbone decision, 12 per contextual query, and 8 per relational expert call. At one step the experts share the smaller of 22 units and 65% of the quota left after the backbone. The rule ranks relevant experts by estimated benefit per cost. Available clause evidence determines whether each expert is eligible. The simulator accounts for graph maintenance inside its backbone path, even when the relational expert is disabled. The graph updates from relevant observations, with image-plane relations computed only for observations from the same step. The depth-based proximity cutoffs are 2.35 m for next-to and 3.3 m for near. These are original synthetic thresholds, separate from the paper's normalized bounding-box distances. Pruning flags unsupported referent hypotheses in the trace without erasing the underlying observed object.

The surrogate uses coarse region scores, viewpoint distance, previous grounding, and a seeded tie-break term. It uses the scenario target ID only to evaluate a completed episode. Observed candidates nominate neighboring viewpoints or stop. The highest refined action probability determines the next state. The eight-step evaluation cap bounds unsuccessful episodes.

The lab omits the learned vision–language backbone, CLIP, YOLOv10n, semantic encoders, NMS over detector proposals, the learned spatial classifier, dual-ascent training, and hardware timing. Furniture, observations, expert evidence, and scenario outcomes are synthetic. A correct synthetic run is an illustration of the reasoning mechanism. Surface occlusion is approximate. The policy approximates wall occlusion with center rays and does not perform per-pixel object segmentation or panoramic feature extraction. The room geometry and mesh rendering are original, with no stock textures, third-party models, or new dependencies.

## Reading the Benchmark Tables

- **Table 1.** The main R2R comparison includes both seen and unseen validation splits. DyGRAV's unseen SR and SPL are 80.28% and 76.41%. The lab uses the unseen-only Table 2 for the fuller metric breakdown.
- **Table 2.** In-domain R2R validation unseen. The DyGRAV row has 8.19% expert triggers, 230.44 ms/step, 82.38% attribute F1, 79.22% relation F1, and 97.33% episode budget adherence.
- **Table 3.** R2R-trained models evaluated directly on RxR validation unseen without target training. The DyGRAV row has 67.24% SR, 61.38% SPL, 70.49% attribute F1, and 97.05% episode budget adherence. This table supplies no timing, trigger, or relation F1 value.
- **Table 4.** Component ablations on R2R validation unseen. The full row reports 80.34% SR, 76.19% SPL, 230.16 ms/step, and 8.08% trigger rate. These are the ablation-run values. Table 2 gives the main comparison values. No fast-path-only row appears.
- **Figure 3.** The RxR controlled-sensor budget sweep uses a separate protocol from the benchmark tables. Its peak 51.4% SPL at a 6.1% trigger rate must remain tied to that protocol.

RxR-FG is a separate diagnostic subset described in §3.7. Attribute and relation F1 use the values printed in the respective benchmark table. The lab does not reproduce the RxR-FG subset.

The mean latency is the paper’s hardware measurement. Episode adherence is the fraction of full episodes below the paper’s budget limit. The lab’s expense counters are simulated units. The distinctions follow §3.5, §3.8, and §4.6.

The lab’s linked observation, score, and decision views take explanatory design cues from [The Building Blocks of Interpretability](https://distill.pub/2018/building-blocks/). No code or assets from that article are used.
