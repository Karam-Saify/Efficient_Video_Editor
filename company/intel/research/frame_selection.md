# Frame selection: citation check and v0 recommendation (S-09)
Author: research-lead · Date: 2026-11-28 · Access date for all links: 2026-11-28
Evidence level of this note: E1 (preprint/paper abstracts and one HTML full text read; nothing run on our data). Confidence per claim below.

## 1. Citation verification (ADR-0018)

| Cited as | Verdict | Actual paper | Venue / year | Link |
|---|---|---|---|---|
| AKS (CVPR 2025) | VERIFIED (high confidence) | "Adaptive Keyframe Sampling for Long Video Understanding", Tang, Qiu, Xie, Tian, Jiao, Ye | CVPR 2025 (arXiv comment + CVF proceedings, pp. 29118-29128); arXiv v1 28 Feb 2025 | https://arxiv.org/abs/2502.21271 ; https://openaccess.thecvf.com/content/CVPR2025/html/Tang_Adaptive_Keyframe_Sampling_for_Long_Video_Understanding_CVPR_2025_paper.html (CVF page returned 403 to my fetch; existence and pages come from search-result metadata, so the pages figure is medium confidence) |
| CSES (2026) | VERIFIED as a preprint, not peer-reviewed (high confidence on existence, medium on details) | "Coverage-Driven Adaptive Keyframe Selection for Video Understanding", Zhang, Luo, Tang, Shi, Li (USTC) | arXiv preprint, v1 1 Aug 2026, no venue listed | https://arxiv.org/abs/2608.00714 |
| HFS (named in brief, not in ADR-0018) | VERIFIED but ambiguous name (medium confidence it is the intended paper) | "HFS: Holistic Query-Aware Frame Selection for Efficient Video Understanding", Yang et al. (PolyU) | arXiv v1 12 Dec 2025; v3 10 Aug 2026; states accepted to ACM Multimedia 2026 main track (stated on arXiv page, not checked against the ACM MM programme) | https://arxiv.org/abs/2512.11534 |

Notes:
- CSES acronym is not expanded on the abstract page; I did not find what the letters stand for. Do not invent an expansion in docs (UNVERIFIED).
- If the Founder meant "hierarchical frame sampling", other papers match that wording: EFS (arXiv 2603.00983, training-free, event-anchored, DINO embeddings, https://arxiv.org/abs/2603.00983) and a "Hierarchical Adaptive Frame Sampling" NeurIPS 2026 poster (https://neurips.cc/virtual/2026/poster/151004). I saw these only as search snippets: UNVERIFIED details. Ask the Founder which "HFS" is meant; the holistic one is the only exact-acronym hit.
- No citation was found to be hallucinated.

### What each paper claims (and what it does not tell us)
- AKS: frame choice as relevance-to-prompt plus coverage, within a fixed token budget. Relevance comes from a cheap vision-language model (BLIP image-text matching by default; CLIP and SeViLA tested) at 1 fps candidates; a judge-and-split recursion (halve a segment until the top-M mean exceeds the overall mean by a threshold). Reported gains vs uniform sampling: LongVideoBench +3.8 to +5.0, Video-MME +0.9 to +2.3 points across three video LLMs (read from arXiv HTML, https://arxiv.org/html/2502.21271v1). The paper says candidate rate of 0.1-0.25 fps still beat baseline. Limitation: smaller gains on Video-MME; no compute figures given.
- CSES: training-free, coverage objective (relevance + temporal + visual redundancy), monotone submodular so greedy has a (1-1/e) style guarantee; claims 4-13x fewer frames scored and 3.1-5.4x faster selection, accuracy "preserved" with no numbers on the abstract page. Preprint, unreviewed. I did not read the full text.
- HFS: needs training (small language model selector, Gumbel-TopK, teacher MLLM distillation). Violates ADR-0020 (no training, no GPU). Not a v0 candidate.

### Transfer to us (calibrated skepticism)
All three are query-conditioned frame selection for video question answering over long (minutes to hours), mostly English benchmark videos, scored by QA accuracy. Our setting differs on every axis: 30-60 s vertical Arabic Shorts, the downstream use is a few keyframes for scoring/describe, no question, and the transcript already carries most meaning. The headline numbers do not transfer. What does transfer is the structure: cheap scorer, relevance plus coverage, adaptive stop. E1 for the idea, E0 for any benefit on our data. Biggest risk to the idea: for short single-take talking-head clips, uniform sampling may already be near-optimal, so the allocator may add complexity for no gain.

## 2. What our code does today (read from src/ingest/__main__.py, lines 86-100)
`keyframes()` takes `per_scene` (default 1) evenly spaced frames inside each PySceneDetect scene, 320 px JPEG, one ffmpeg call per frame. Failure modes: a single-shot talking head gets 1 frame total; a fast-cut clip gets one per scene regardless of how different or redundant scenes are; no motion or diversity signal; no budget.

## 3. Recommended v0 (CPU-cheap, no model download, no new dependency)
Name: coverage-saturation allocator, a non-learned reduction of AKS/CSES ideas.
1. Candidates: decode at 2 fps (1 fps for clips over 60 s) in one ffmpeg pass to 64x36 gray plus a 8x8x8 colour histogram; store features in the cache (key: content hash + analysis version, per ADR-0018). Cost: one decode, seconds on CPU for 60 s.
2. Distance: d(i,j) = 0.5 * L1 histogram distance + 0.5 * normalised mean abs diff of the tiny gray frame. Optional later add-on: CLIP/BLIP score as the relevance term, only if a measured gap appears (propose, not add).
3. Selection: greedy farthest-point (k-center, the same greedy-coverage shape as CSES) seeded with each scene's middle frame; add the frame with the largest min-distance to the chosen set.
4. Stop rule (the "coverage saturates" in ADR-0018): stop when the largest min-distance falls below tau, or the budget cap is hit. Budget cap B = clamp(scene_count + ceil(duration/15), 3, 8). Floor of 3 gives a single-shot clip start/mid/end.
5. Task hook: optionally force-include frames at caption cue midpoints for the first N cues so the describe stage can align frames with speech. Optional, off by default.
6. Keep the rule that only a few frames reach the LLM (CLAUDE.md rule 1): B max 8.
Parameters tau and the B formula are placeholders; they must be set in a preregistration before any comparison, not tuned on the test clips.

Why this over AKS directly: AKS needs a BLIP forward pass per candidate frame (CPU heavy, ~1 GB model class) and a query; we have no query at ingest. Why not HFS: training. Why not pure uniform: it is the baseline we must beat.

## 4. Proposed minimal test (for a later T2 prereg, not run now)
- Hypothesis: the allocator reaches at least the same scene-coverage of human-marked key moments as per-scene-1 with 25% fewer or equal frames, on our golden clips.
- Metric: recall of human-marked key moments within +/-1 s of a selected frame, mean over clips; secondary: frames per clip, wall time.
- Pass: recall >= baseline recall and frames <= 0.75 x baseline, or recall >= baseline + 0.10 at equal frames. Kill: recall < baseline - 0.05, or wall time > 10 s per 60 s clip on 2 CPU cores. (Proposed, not locked; Founder/Assurance to confirm before lock.)
- Data: dataset IDs from data/golden/MANIFEST.md; needs human key-moment labels (Creative to supply). Blocked on clips with verified rights.
- Would change: whether ADR-0018's allocator is built beyond this v0, or ingest stays at per-scene-1.

## 5. Gaps and asks
- Founder: which "HFS" is meant (holistic vs hierarchical).
- Optional paywall/PDF reads: none required; CVF PDF could be fetched manually if page numbers matter (low value).
- CSES full text not read; claims beyond the abstract are UNVERIFIED.
