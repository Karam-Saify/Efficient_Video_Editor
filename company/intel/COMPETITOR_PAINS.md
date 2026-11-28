# Competitor pains mapped to our tracker (S-29, ADR-0026)
Author: product-lead · Date: 2026-11-28 · Sources: `company/intel/competitors/*.md`, `company/intel/PRICING_WATCH.md`, `company/intel/research/*.md` (each carries its own links and 2026-11-28 access date).
Counts are from small, non-random Trustpilot samples (n≈5-24 visible reviews per vendor); they show a theme exists, not how common it is. E0.
Mapping: an existing ID from `company/state/TRACKER.md` (read-only; checked 2026-11-28), or NEW with a proposed task line for the Operator to number. "Done" means the tracker says Done, not that the pain is solved.
Persona codes: P1 Founder-creator, P2 Arabic explainer creator (hypothesis), P3 small business/store (hypothesis).

| # | Pain | Who suffers it (source) | Persona | Tracker | Status of our answer |
|---|---|---|---|---|---|
| 1 | Arabic/RTL unsupported | OpusClip (help article), Descript (Latin-only list), Meta Edits (list, secondary) | P1, P2 | T-010 (caption height); NEW-1 | Rendering works (E6); presets violate height bound (T-010 Todo). NEW-1 = the PT-1 side-by-side |
| 2 | Arabic quality unknown at CapCut/Captions/Submagic/Kapwing (claimed, untested) | `capcut.md`, `captions.md`, `mena.md` | P1, P2 | NEW-1 | Untested |
| 3 | Dialect/Levantine transcription | Nobody names Lebanese (`mena.md` s2) | P1, P2 | T-021, T-022, T-023 (all Todo/Blocked) | Our ASR fails today (Founder S1); blocked on Founder labels |
| 4 | Code-switching Arabic+English/French breaks ASR | Whisper (Casablanca WER 90.9 on CS) | P1, P2 | NEW-2 | No task exists. ADR-0010 claim has no experiment |
| 5 | Latin-script words transliterated/dropped in captions | same | P1, P2 | NEW-2 | same |
| 6 | Per-script caption size (Arabic vs Latin) | our gap, `docs/CAPABILITIES.md` `per_script_size` | P1, P2 | NEW-3 | EXP-008 O1 Sev-2 not landed, no tracker row |
| 7 | Credits burned with no usable result | CapCut 6/23, Descript ~8/22, Captions 4/20, Kapwing (`capcut.md`, `descript.md`, `captions.md`, `mena.md`) | P2 | T-041 (failure-rate budget), T-004 (Done: `src/cost`) | Cost per successful export is the metric (ADR-0015); budget unset until Founder answers T-041 |
| 8 | Unpredictable cost per edit (10-40 credits; model-routed) | Captions, Descript | P2 | T-004 (Done), T-041; NEW-4 | NEW-4 = show a per-Short cost line to the user before running; needs measured numbers (M2.5) |
| 9 | Billing continues after cancel, refunds refused, cancel hard | CapCut 6+5/23, Descript ~10/22, Captions 9/20, Opus 2/5, Submagic, Kapwing | P2 | T-042 (pricing anchors); NEW-5 | NEW-5 = written pilot/launch terms: cancel in one step, no charge on failed run. No code |
| 10 | Paywall/watermark at export, 720p free | CapCut 4/23, Captions 2/20, Opus/Vizard/Descript/VEED free tiers | P2 | T-042; NEW-6 | Our dev outputs carry platform IDs and cropped watermark (STATE F8): not publishable. NEW-6 = clean-output check before any pilot delivery (assurance) |
| 11 | Support unreachable/automated | CapCut 8+/23, Opus 3/5, Captions 3/20 | P2 | T-038 (pilot jobs delivered, concierge) | Concierge pilot is the answer at n=5 only |
| 12 | AI mistakes are hard to fix; captions hard to edit | OpusClip (eesel, non-independent), Underlord overwrites layouts | P2 | T-003 (Done: ops + undo); NEW-7 | Ops list has no caption-text edit op (trim, delete_words, set_caption_style, add_zoom, set_duration). NEW-7 = edit_caption_text op; maps to 4.3 |
| 13 | Cannot batch/chain, loses custom layout/fonts | Underlord (1 thread, 2 votes) | P2 | T-006 (Done: recipes) | Single-source recipes only; batch not in scope before M4. No new task |
| 14 | Clips cut before the punchline | OpusClip (eesel) | P1, P2 | T-013 (silence vs no-word gap) | Partial; selection quality is M3 (3.2), no new task |
| 15 | Crashes, failed or non-reproducible exports | Descript ~9/22, Kapwing, Meta Edits (aggregators) | P1, P2 | T-011 (determinism), T-012 | Ours not deterministic either; do not market |
| 16 | Virality score is unvalidated | OpusClip | none | none | Deliberately not built. Rejected: no exit criterion |
| 17 | Data/training terms are broad or ambiguous | OpusClip ToS/privacy | P1, P2 | T-033, T-034 | Both Founder-pending. Legal review of any public privacy claim: NEW-8 |
| 18 | Text overlay, music, stills (table-stakes features) | CapCut, Opus brand kit | P3 | T-009, T-008 | Todo; they gate 8 recipes. Priority is Engineering's call within M4 4.3 |
| 19 | Free floor makes price meaningless | Meta Edits, TikTok Symphony | P2, P3 | T-042; NEW-9 | NEW-9 = pilot pricing question set in intake: "what do you pay now, what would you pay" (PT-6) |
| 20 | Rights of footage fed to third-party tools in tests | our own risk, not a competitor pain | n/a | T-035 related; NEW-10 | Dev clips are internal-only (ADR-0006) and must not be uploaded to rivals' free tiers |
| 21 | Evidence holes in competitor intel itself | `capcut.md`, `captions.md`, `platforms.md` | n/a | NEW-1 | Hands-on checks (Edits, CapCut, Captions, Descript Arabic) are Founder-only, no agent logins |
| 22 | On-device ASR accuracy/memory on phones | on_device_and_render.md | P2 | T-039 (bench on 3 phones) | Not a wedge claim; Founder bench runs are the evidence |
| 23 | Whisper tiny/base/small Arabic number unverified | research gap | n/a | NEW-11 | Low priority; read arXiv 2212.04356 Table 13 |

## Proposed NEW task lines (Operator to number; none written to TRACKER.md)
| Proposed | Item | Owner | Maps to | Cost |
|---|---|---|---|---|
| NEW-1 | PT-1 Arabic caption side-by-side vs CapCut, Captions, Meta Edits on Founder-owned or self-recorded footage; Creative scores blind | creative-lead (scores), founder (runs) | M1 1.2; K-1 in `docs/COMPETITIVE_ADVANTAGE.md` | Founder ~30 min, 0 tokens. Needs Founder OK on competitor terms |
| NEW-2 | Code-switching ASR EXP: prereg with Latin-token recall + PolyWER-style metric; Whisper turbo control vs Cohere challenger (Cohere needs Founder to accept HF terms; CPU speed, timestamps, size unverified) | research-lead | M1 1.1 scope risk; ADR-0010 | Blocked on T-021/T-022; compute small |
| NEW-3 | Land EXP-008 O1 per-script caption size fix | engineering-lead | M1 1.2 / M4 4.3 | Eng-owned; no tokens |
| NEW-4 | Per-Short cost line shown to the creator before a run | engineering-lead (how) / product-lead (copy) | 2.5, 3.4 | After M2 measured cost |
| NEW-5 | Written pilot terms: cancel in one step, no charge on failed run, no watermark | product-lead | M5; pilot (ADR-0023) | ~1 Founder review |
| NEW-6 | Clean-output check (metadata stripped, no platform watermark) before any pilot delivery | assurance-lead | M5 5.1; T-012 F8 | Small |
| NEW-7 | `edit_caption_text` op (+ validator bounds) so a creator can fix an ASR word by chat | engineering-lead | M4 4.3 | Eng-owned |
| NEW-8 | Legal read of any public privacy/"no training" claim | assurance-lead + Founder | A15 in advantage doc | Founder decision |
| NEW-9 | Add WTP and current-tool questions to the partner intake | product-lead | M5/M6 interviews | ~0 |
| NEW-10 | Rule: no dev/quarantine footage uploaded to third-party tools; use owned footage | assurance-lead | ADR-0006, RR-018..022 | 0 |
| NEW-11 | Read Whisper paper Table 13 (Arabic WER tiny/base/small) | research-lead | on-device claim hygiene | ~10 min |

Rejected (no exit criterion): virality score (16), brand-kit/template/MCP breadth, smart render, Symphony-style avatars/generation.
