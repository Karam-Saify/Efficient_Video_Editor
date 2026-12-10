# TRACKER: single source of truth for work items
<!-- Founder instruction 2026-11-23. Edit rows by hand; then run `python tools/tracker.py` to regenerate the stats.
     CI runs `python tools/tracker.py --check`. It fails on a Done row without evidence, a missing evidence path,
     a bad status, a duplicate ID, or stale stats.
     Status: Todo | Doing | Blocked | Done | Dropped. Evidence: backticked repo paths, commit hashes, or a short note.
     STATE.md stays the session snapshot (milestone, blockers, key numbers); the work items live here.
     BUILD_CHECKLIST.md is replaced by this file (it never existed in this repo; nothing to archive). -->

<!-- stats:start -->
**89 items · 14 done (16 %)** · Todo 51 · Doing 16 · Blocked 8 · Done 14 · Dropped 0  
Open by owner: assurance-lead 4, creative-lead 2, engineering-lead 44, founder 14, operator 4, product-lead 3, research-lead 4
<!-- stats:end -->

## Engine and product
| ID | Item | Owner | Status | Evidence | Updated |
|---|---|---|---|---|---|
| T-001 | Build mode recorded (ADR-0006); dev clips in quarantine/dev | operator | Done | `company/decisions/ADR-0006-build-mode.md` | 2026-11-23 |
| T-002 | Honest engine + multilingual ingest (H-0024) | engineering-lead | Done | `company/handoffs/H-0024-return.md`, `docs/CAPABILITIES.md` | 2026-11-23 |
| T-003 | Edit ops + undo + end-to-end demo (H-0025) | engineering-lead | Done | `company/handoffs/H-0025-return.md`, `examples/ops` | 2026-11-23 |
| T-004 | Week 1 A: cost baseline + `src/cost` (H-0027, H-0032) | engineering-lead | Done | `docs/COST_BASELINE.md`, `company/handoffs/H-0032-return.md` | 2026-11-23 |
| T-005 | Week 1 B: device bench page (H-0030) | engineering-lead | Done | `bench/README.md`, `company/handoffs/H-0030-return.md` | 2026-11-23 |
| T-006 | Week 1 C: recipe language + 12 recipes + compiler, 33/36 compile (H-0028, H-0029) | engineering-lead | Done | `docs/RECIPE_LANGUAGE.md`, `company/handoffs/H-0029-return.md` | 2026-11-23 |
| T-007 | Week 1 D: prompt form, fake doors, EXP-011, AdKraft (H-0031) | product-lead | Done | `company/handoffs/H-0031-return.md` | 2026-11-23 |
| T-008 | `photos_to_video`: still-image sources in the renderer | engineering-lead | Todo | — | 2026-11-23 |
| T-009 | Text overlay (non-spoken text; unblocks 8 recipes) | engineering-lead | Todo | — | 2026-11-23 |
| T-010 | Caption presets `clean`/`bold_box` sit at 83 % height, bound is 72 % | engineering-lead | Todo | `company/handoffs/H-0029-return.md` | 2026-11-23 |
| T-011 | H-0026 F1: render not byte-deterministic (standard needs Founder) | engineering-lead | Todo | `company/handoffs/H-0026-review.md` | 2026-11-23 |
| T-012 | H-0026 F4–F8: malformed ops error, emoji/length validation, tail snap, strip metadata | engineering-lead | Todo | `company/handoffs/H-0026-review.md` | 2026-11-23 |
| T-013 | H-0026 F3: no-word gaps are not silence (audio-energy check) | engineering-lead | Todo | `company/handoffs/H-0026-review.md` | 2026-11-23 |
| T-014 | H-0033 S3 F6–F13 (price citations, units, caption collision, bench ASR "ok", SRI, door wording, error order, string params) | engineering-lead | Todo | `company/handoffs/H-0033-review.md` | 2026-11-23 |
| T-015 | Fake-door waitlist line names the form host (H-0034 leftover) | product-lead | Todo | `company/handoffs/H-0034-return.md` | 2026-11-23 |
| T-016 | H-0020 hook gaps (no return; WIP tests parked) | engineering-lead | Blocked | `company/handoffs/H-0020-wip/test_protect_hook.py` | 2026-11-23 |
| T-017 | PR `t2/install-company-os` → `main` | operator | Todo | — | 2026-11-23 |
| T-018 | Tracker + `tools/tracker.py --check` in CI | operator | Done | `tools/tracker.py`, `.github/workflows/ci.yml`, `tests/unit/test_tracker.py` | 2026-11-23 |

## ASR (Founder S1 correction)
| ID | Item | Owner | Status | Evidence | Updated |
|---|---|---|---|---|---|
| T-020 | Intake Download (9), (10); drop duplicate (4); ADR-0022 | operator | Done | `company/decisions/ADR-0022-founder-spot-check-data-claims.md`, `company/positions/05-assurance/DATA_RIGHTS.md` | 2026-11-23 |
| T-021 | Fill `quarantine/dev/LABELS.csv` (ground truth) | founder | Todo | — | 2026-11-23 |
| T-022 | EXP-012 ASR diagnostic (multi-window LID, VAD, Demucs, turbo vs v3, auto vs ar) | research-lead | Blocked | waits for T-021 | 2026-11-23 |
| T-023 | Pipeline ASR fixes after Founder verdict (per-segment LID, ASR_SUSPICIOUS, vocal separation, ASR config in manifest) | engineering-lead | Blocked | waits for T-022 | 2026-11-23 |
| T-024 | EXP-013 Common Voice Arabic baseline | research-lead | Blocked | `company/handoffs/H-0036-return.md` (Founder must download via MDC account) | 2026-11-23 |
| T-025 | Re-upload the ~4 clips that never arrived | founder | Todo | — | 2026-11-23 |

## Founding Creator pilot (ADR-0023, days 1–10)
| ID | Item | Owner | Status | Evidence | Updated |
|---|---|---|---|---|---|
| T-030 | Consent kit + intake/feedback forms + eval-set licences (H-0034) | assurance-lead | Done | `company/positions/05-assurance/CONSENT_KIT.md`, `company/handoffs/H-0034-return.md` | 2026-11-23 |
| T-031 | Annotation schema + Footage Intelligence v0 storyboard (H-0035) | engineering-lead | Done | `schemas/annotation.schema.json`, `docs/FOOTAGE_INTELLIGENCE.md`, `company/handoffs/H-0035-return.md` | 2026-11-23 |
| T-032 | Daily Assurance review of H-0035 (ADR-0025, `t_start_ms`, ADR-0014) | assurance-lead | Todo | — | 2026-11-23 |
| T-033 | Claude account model-training setting confirmed OFF | founder | Todo | — | 2026-11-23 |
| T-034 | Sign ADR-0024 (90-day retention) | founder | Todo | `company/decisions/INDEX.md` | 2026-11-23 |
| T-035 | SHAMS route: permission / lawyer / drop | founder | Todo | `company/handoffs/H-0034-return.md` | 2026-11-23 |
| T-036 | Partners recruited with signed consent: 0/5 (Founder's store = #1) | founder | Todo | — | 2026-11-23 |
| T-037 | Source videos with rights: 0/20–30 | founder | Todo | — | 2026-11-23 |
| T-038 | Jobs delivered (2 versions each): 0/5 | operator | Todo | — | 2026-11-23 |
| T-039 | Bench run on 3 phones (incl. lowest-end) | founder | Todo | `bench/README.md` | 2026-11-23 |

## E15 Studio prototype (ADR-0027, branch `proto/studio`)
| ID | Item | Owner | Status | Evidence | Updated |
|---|---|---|---|---|---|
| T-050 | Studio build record + shared contract + briefs H-0037..H-0044 | operator | Done | `company/decisions/ADR-0027-studio-prototype-build.md`, `company/handoffs/STUDIO-contract.md`, `company/handoffs/STUDIO-founder-spec.md` | 2026-11-28 |
| T-051 | UX spec + EN/AR copy + icon list + two-options + pains→choices (H-0037) | creative-lead | Doing | `company/handoffs/H-0037-brief.md` | 2026-11-28 |
| T-052 | Trend library v0 (20 dated entries) + fake-door/waitlist notes + label rule (H-0044) | product-lead | Doing | `company/handoffs/H-0044-brief.md` | 2026-11-28 |
| T-053 | Backend: FastAPI, jobs, versions undo/redo, preview/export, Remix, Create routes, access, retention, CI (H-0038) | engineering-lead | Todo | `company/handoffs/H-0038-brief.md` | 2026-11-28 |
| T-054 | Web frontend per STUDIO_UX.md, RTL, a11y, screenshots (H-0039) | engineering-lead | Done | `company/handoffs/H-0047-return.md`, review PASS + fix 1 closed `company/handoffs/H-0047-review.md` | 2026-11-29 |
| T-055 | Lighting, zoom modes, caption/text animations, majority-script direction; S-20 folded (H-0040) | engineering-lead | Doing | `company/handoffs/H-0040-brief.md` | 2026-11-28 |
| T-056 | Background (Beta), voice-over ducking, 20 SFX + auto SFX (H-0041) | engineering-lead | Doing | `company/handoffs/H-0041-brief.md` | 2026-11-28 |
| T-057 | Still images (S-19 folded), logo → 3 s video in 2 sizes, photos_to_video (H-0042) | engineering-lead | Doing | `company/handoffs/H-0042-brief.md` | 2026-11-28 |
| T-058 | Ideas + content via Claude with caching and caps (S-16, S-25 folded), offline mode, waitlist (H-0043) | engineering-lead | Doing | `company/handoffs/H-0043-brief.md` | 2026-11-28 |
| T-059 | Licence pass on every Studio asset and model before asset branches merge | assurance-lead | Todo | — | 2026-11-28 |
| T-060 | Creative critique round (§7G): top 5 issues fixed, before/after screenshots | creative-lead | Todo | — | 2026-11-28 |
| T-061 | Final Studio review + spec §6 acceptance run (one review, H-0045) | assurance-lead | Todo | — | 2026-11-28 |
| T-062 | Add `ANTHROPIC_API_KEY` as a Codespace secret so live Ideas/Content can be accepted | founder | Todo | `company/decisions/ADR-0027-studio-prototype-build.md` | 2026-11-28 |
| T-063 | Resume parked sprint items S-14, S-17, S-18 (rest), S-21, S-23, S-24, S-28, S-30 (WIP intact in worktrees) | operator | Blocked | waits for T-061 | 2026-11-28 |
| T-064 | EXP-008 amendment record: caption base direction = majority script (ADR-0027 item 6) | research-lead | Todo | — | 2026-11-28 |

## E16 MVP 10 Dec (ADR-0029, branch `proto/studio`)
| ID | Item | Owner | Status | Evidence | Updated |
|---|---|---|---|---|---|
| T-065 | ADR-0029 MVP sprint rules R1–R4 + fixed scope | operator | Done | `company/decisions/ADR-0029-mvp-sprint-10-dec.md` | 2026-11-29 |
| T-066 | Upload + consent checkbox | engineering-lead | Doing | upload works (H-0047); consent checkbox missing | 2026-11-29 |
| T-067 | Transcription as background job with real progress | engineering-lead | Doing | works on 1 EN clip; progress jumps 5→80%; Arabic ASR blocked (T-085) | 2026-11-29 |
| T-068 | Auto edit: silence/filler rules + recipe structure | engineering-lead | Doing | H-0047, 1 clip | 2026-11-29 |
| T-069 | Readable captions: outline/box, auto contrast, safe zones, auto position | engineering-lead | Doing | position H-0048; outline/animations H-0049 running | 2026-11-29 |
| T-070 | Caption editor: inline text + timing, saved human_verified, captions-only re-render | engineering-lead | Todo | R3 fallback for ASR | 2026-11-29 |
| T-071 | Caption animations: word highlight + pop; Arabizi + Arabic-French tests | engineering-lead | Doing | H-0049 running | 2026-11-29 |
| T-072 | Lighting Auto/Brighter/Warm/Cool; default strength set by creative from 3 before/after frames | engineering-lead | Doing | H-0048 PASS-WITH-FIXES; strength value pending | 2026-11-29 |
| T-073 | Zoom in/out by rules | engineering-lead | Doing | zoom in works (H-0047); zoom out not yet | 2026-11-29 |
| T-074 | Sound effects by rules, licensed CC0 | engineering-lead | Todo | stretch today | 2026-11-29 |
| T-075 | Remix (recipes) | engineering-lead | Doing | H-0047, 1 clip | 2026-11-29 |
| T-076 | Voice-over: record own voice + ducking | engineering-lead | Todo | — | 2026-11-29 |
| T-077 | Undo/redo | engineering-lead | Doing | tests in tests/test_app.py | 2026-11-29 |
| T-078 | Export 1080×1920 | engineering-lead | Doing | 51–57 s, 1 clip | 2026-11-29 |
| T-079 | Background change (Beta, only if it works on 3 clips by 7 Dec) | engineering-lead | Todo | — | 2026-11-29 |
| T-080 | Create: logo → 3 s video, 5 templates, 2 sizes | engineering-lead | Todo | — | 2026-11-29 |
| T-081 | Create: photos → video | engineering-lead | Todo | recipe photos_to_video exists; stills WIP on sprint/19-stills | 2026-11-29 |
| T-082 | Create: ideas + script/shot list (LLM, capped, curated trends labelled) | engineering-lead | Todo | needs T-062 API key; src/llm WIP on sprint/16-llm-wrapper | 2026-11-29 |
| T-083 | Waitlist cards: avatar + AI voice | engineering-lead | Todo | — | 2026-11-29 |
| T-084 | Access token on every request + rate limit (before any partner) | engineering-lead | Todo | — | 2026-11-29 |
| T-085 | [ASR] robustness: multi-window language detection, Demucs when music is loud, ASR_SUSPICIOUS → caption editor | engineering-lead | Todo | full labelled diagnostic when LABELS.csv exists (EXP-012) | 2026-11-29 |
| T-086 | R1 acceptance: every feature on ≥3 real clips (EN + AR) end to end | assurance-lead | Todo | ADR-0029 R1 | 2026-11-29 |
| T-087 | Milestone summary docs/MILESTONE_SUMMARY.md (end of each day) | operator | Todo | — | 2026-11-29 |

## E17 Research-measured improvements (ADR-0030, branches `research/*`)
| ID | Item | Owner | Status | Evidence | Updated |
|---|---|---|---|---|---|
| T-088 | Step 0 harness: bench/testset manifest+hash, asr_eval, direction_eval, latency_cost, run_all, docs/KPIS.md. ACCEPTED (H-0057); parked behind MVP; N5 manifest-id rule due before intake; intake waits on Founder labels+clips | engineering-lead | Blocked | H-0057 | 2026-12-10 |
| T-089 | BASELINE run recorded (ours, whisper large-v3, CapCut) | engineering-lead | Blocked | needs T-098 | 2026-12-10 |
| T-090 | docs/research/TRIAGE.md: 120 papers → Use-now / Later / Skip | research-lead | Todo | — | 2026-12-10 |
| T-091 | R1 dialect-aware ASR choice (#69, #70) | engineering-lead | Todo | after T-089 | 2026-12-10 |
| T-092 | R2 code-switching per-window language (#71) | engineering-lead | Todo | after T-091 | 2026-12-10 |
| T-093 | R3 vocal isolation before ASR | engineering-lead | Todo | — | 2026-12-10 |
| T-094 | R4 low-confidence caption repair via LLM (#17, #111) | engineering-lead | Todo | needs API key T-062 | 2026-12-10 |
| T-095 | R5 Arabizi normalisation (#74) | engineering-lead | Todo | — | 2026-12-10 |
| T-096 | R6 majority-script direction + bidi isolates | engineering-lead | Todo | builds on step3/captions | 2026-12-10 |
| T-097 | R7 schema-constrained edit plans (#113, #114) and R8 cheaper AI calls (#94, #96, #68, #67, #106) | engineering-lead | Todo | needs API key; R8 needs Founder 1–5 ratings | 2026-12-10 |
| T-098 | Founder: 20 tagged clips + hand-corrected LABELS.csv + CapCut SRT exports | founder | Todo | — | 2026-12-10 |
| T-100 | Kaggle GPU notebook bench/kaggle/run_bench.ipynb + docs/COMPUTE.md | engineering-lead | Todo | H-0052 (after H-0051) | 2026-12-10 |
| T-099 | After creators (do not start): #54 Atlas-Chat, #53 ARADICE, #4 LogoMotion, #13 SyncCLIPAgent, #91, #79/#80/#81 | product-lead | Blocked | after creators (ADR-0030) | 2026-12-10 |

## Founder decisions pending
| ID | Item | Owner | Status | Evidence | Updated |
|---|---|---|---|---|---|
| T-040 | ADR-0014 `provenance.recipe` (Assurance: accept with F13) and ADR-0025 annotation schema | founder | Todo | `company/decisions/INDEX.md` | 2026-11-23 |
| T-041 | Budget failure rate and miss rate for the cost ceiling | founder | Todo | `docs/COST_BASELINE.md` | 2026-11-23 |
| T-042 | Pricing-door anchors; form tool | founder | Todo | `company/positions/01-product/FAKE_DOOR_COPY.md` | 2026-11-23 |
| T-043 | Session-2 carryovers: EXP-008 co-verdict, sign ADR-0001 | founder | Todo | — | 2026-11-23 |
