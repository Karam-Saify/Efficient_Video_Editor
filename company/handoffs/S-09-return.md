# Return S-09 (frame-sel)
STATUS: DONE

## Summary
- AKS verified (CVPR 2025, arXiv 2502.21271). CSES verified as an unreviewed arXiv preprint (2608.00714, Aug 2026); acronym expansion UNVERIFIED. HFS exists (arXiv 2512.11534, ACM MM 2026 per arXiv page) but is trainable, so it fails ADR-0020; name is ambiguous (hierarchical variants exist, UNVERIFIED snippets).
- No hallucinated citation found.
- v0 recommendation: non-learned coverage-saturation allocator (tiny-frame + histogram features, greedy farthest-point, stop at tau, budget cap 3-8). No new dependency.
- Benefits on our Arabic Shorts data are E0; papers are English long-video QA. A prereg is proposed in the note, not locked.

## Artifacts
- /workspaces/Efficient_Video_Editor/company/intel/research/frame_selection.md

## Evidence
- Web searches (3) and fetches of arxiv.org/abs/2608.00714, /2512.11534, /2502.21271, /html/2502.21271v1, all accessed 2026-11-28; CVF page returned 403 (page range from search metadata, medium confidence).
- src/ingest/__main__.py lines 86-100 (keyframes per_scene); ADR-0018.

## Deviations
- None. Did not append SEARCH_LOG.md or EVIDENCE_LIBRARY.md (outside OWNED PATHS); Operator may add the 3 queries and papers.

## Open questions
- Which "HFS" does the Founder mean?
- Human key-moment labels (Creative) and rights-cleared clips needed before any test.

## Confidence
High on AKS/CSES/HFS existence and venues; medium on recommendation (untested on our data).

## ROI note
Cost: about 10 tool calls, no money. Value: closes the ADR-0018 verification gap and gives Engineering a no-model v0 spec, avoiding a BLIP dependency and a training-based method.
