# Code-switching ASR (Arabic+English, Arabic+French): literature, models, datasets
Brief S-08 · research-lead · access date for every link: 2026-11-28 · Evidence level: E1 (literature summary; no experiment run) · Context: ADR-0010 (code-switching first-class, Arabic-first launch).
Method note: read via abstract/HTML/model-card fetches (fetch tool returns summaries; full-PDF methods NOT read except Casablanca tables). Items not verified in a primary page are labelled UNVERIFIED.

## 1. Bottom line
- Vanilla Whisper does not do code-switching (CS) in Arabic dialect speech. Casablanca: Whisper-large-v3 never emitted Latin-script CS words, transliterated them, and translated when language was forced to English (WER 90.9 auto-language on CS segments). Confidence: high (peer-reviewed, 1 paper). Transfer to Lebanese: UNVERIFIED (Casablanca has no Lebanese/Syrian data).
- Newer open Arabic ASR models (2026) claim CS support, but evidence is vendor-reported and thin; none is verified on Arabic+French or on Lebanese.
- No public benchmark found for Lebanese+English/French CS. Closest: Egyptian+English (ArzEn), Emirati+English (Mixat), Algerian+French+English (CAFE).
- CPU constraint (2 cores, no GPU) rules out the strongest-claimed model (Jais-ASR, ~6B, GPU) in practice.

## 2. Papers (2023-2026)
| Paper | Finding relevant to us | Limits / transfer |
|---|---|---|
| Casablanca, arXiv 2410.04527 (2024) https://arxiv.org/html/2410.04527v1 | Zero-shot avg WER (with preprocessing): Whisper-lg-v2 63.2, lg-v3 63.0, SeamlessM4T-v2 66.1, MMS-1b-all 86.3. Jordan ~39.7, Palestine ~50 (nearest to Lebanese). 1,454 CS segments (234 en, 1,220 fr). Whisper-v3 on CS: auto 90.89, forced-en 131.54, forced-ar 103.57. | No Lebanese. Dataset licence not stated on page (UNVERIFIED). Numbers are dialect-conversation, not Shorts. |
| CAFE, arXiv 2411.13424 (2024) https://arxiv.org/abs/2411.13424 | Algerian Arabic/French/English, ~37 h (2h36 manual). Whisper-lg-v2/v3 "struggle"; best reported pipeline WER 0.538, MER 0.310. | Abstract does not say which config gave these figures. Only 2.6 h gold. Maghrebi French mix differs from Levantine. |
| SAGE, arXiv 2506.22143 (MLSP 2025) https://arxiv.org/abs/2506.22143 | Spliced synthetic CS audio; 31.1% WER on Ar-En CS, beats Whisper-large-v2 by 8.4 abs. and USM by 5.5 abs. | Models/data release not stated (UNVERIFIED). Datasets not named on page. Not usable as a model candidate. |
| Dialectal Coverage and Generalization in Arabic ASR, ACL 2025 https://aclanthology.org/2025.acl-long.1427 (arXiv 2411.05872) | Open pretrained/fine-tuned models for 17 countries and multilingual ones for embedded languages; reports en/fr CS challenges monolingual Arabic models; multilingual training helps CS but hurts monolingual. | Abstract only read; licences and numbers UNVERIFIED. Levantine coverage not named. |
| PolyWER, EMNLP Findings 2024 https://aclanthology.org/2024.findings-emnlp.356.pdf | Standard WER over-penalises CS (script/transliteration/translation variants); multi-reference metric. | PDF body not readable by tool; only search-summary used (UNVERIFIED in detail). Directly relevant to metric design for any EXP. |
| ArzEn-LLM, arXiv 2406.18120 https://arxiv.org/abs/2406.18120 | Whisper for Egyptian Ar-En CS ASR plus LLM translation; code/models open. | No WER on the abstract page. |
| Benchmarking commercial ASR on CS (Ar/Fa/De), arXiv 2605.19069 https://arxiv.org/pdf/2605.19069 | Commercial systems only; dataset on HF. | Commercial = out of scope (paid, closed). Only dataset is of use. |
| Mixat, SIGUL 2024 https://aclanthology.org/2024.sigul-1.26 | Emirati-English, 15 h; tested Whisper, MMS, ArTST. | WER values not retrieved (UNVERIFIED). |

## 3. Candidate open models (CPU view)
| Model | Size / licence | Reported CS evidence | CPU / practical | Verdict |
|---|---|---|---|---|
| Whisper large-v3 / large-v3-turbo https://huggingface.co/openai/whisper-large-v3-turbo | turbo ~0.8B (4 decoder layers), MIT | Poor on CS (Casablanca, CAFE above). Card says uneven on low-resource languages; no CS statement. | Already in stack via faster-whisper int8 (project docs). | Keep as control/baseline. |
| Cohere Transcribe Arabic (06/07-2026) https://huggingface.co/CohereLabs/cohere-transcribe-arabic-06-2026 · https://cohere.com/blog/transcribe-arabic | ~2B, Apache-2.0, Conformer enc-dec | Vendor: avg WER 25.87 vs Whisper-v3 36.86 on Open Universal Arabic ASR Leaderboard (6 sets, none CS-specific); Casablanca 49.71 vs 71.81. CS evidence = 2 single samples + unpublished human eval. Card itself says "inconsistent performance on code-switched audio". | CPU not stated (UNVERIFIED). Needs a language tag; NO timestamps, NO diarisation; hallucinates on noise (needs VAD). Files behind login + terms acceptance. | Candidate, with blockers (see §5). |
| Jais-ASR (IFM) https://huggingface.co/IFM/Jais-ASR | ~6B BF16 (11.4 GB), Apache-2.0 | Vendor: macro WER 22.85 on same leaderboard; `code_switch=True` keeps en/fr/es/it spans in original script (claim, no CS WER seen). | Card asks for ~12 GB GPU, trust_remote_code. Not CPU-feasible at our budget (>2 GB download rule too). | Reject for CPU EXP; note for a future GPU/paid tier. |
| SeamlessM4T-v2-large (2.3B), MMS-1b-all (1B) | licences not checked (UNVERIFIED; both reported by Casablanca) | Zero-shot worse than or equal to Whisper (above). | Heavy | Not recommended. |
| Fine-tuned dialect Whisper (Casablanca whisper-egyptian etc.) | derived from large-v2 | Best of their variants for Jordan 46.45 / Palestine 54.13 (with preprocessing) | Release/licence UNVERIFIED | Watch only. |
Caveat: leaderboard numbers are vendor-reported ("as of 07.07.26"); Cohere's own text has internal inconsistencies (ranks first on 4 vs 5 sets). None of these CS claims reach E2.

## 4. Datasets and licences
| Dataset | Content | Licence / access | Use for us |
|---|---|---|---|
| CAFE v2.0.0 https://www.zenodo.org/records/16964503 | Algerian Ar/Fr/En, ~37 h description; v2.0.0 files = small subsets only (~691 MB); large pseudo-labelled set only in v1.0.0 | CC BY 4.0, open download | Only open Ar+Fr CS set found. Algerian, not Levantine. Founder-side download if used (no accepting terms by agents). |
| Casablanca https://arxiv.org/pdf/2410.04527 | 8 dialects, 48 h, CS labels (en+fr) | Licence not stated on pages read (UNVERIFIED); project page dlnlp.ai/speech/casablanca not checked | Best CS-labelled multi-dialect test set; check terms first. |
| Mixat https://h-aldarmaki.github.io/mixat (HF sqrk/mixat-tri) | Emirati+En, 15 h, tri-script annotations for PolyWER | CC BY-NC-SA 4.0 | Eval only, non-commercial restriction conflicts with any product use. |
| ArzEn https://aclanthology.org/2020.lrec-1.523 | Egyptian+En, 12 h, 38 speakers, interviews | Licence/access UNVERIFIED (arzen.camel-lab.com not checked) | Eval candidate; formal interview register, not Shorts. |
| Perle-ai/ASR_Code_Switch https://huggingface.co/datasets/Perle-ai/ASR_Code_Switch | 1.2k clips; visible rows are German-English; pairs include Arabic variants | MIT, no gate seen | Small; Arabic share and quality UNVERIFIED. |
| Common Voice ar (already RR-026) | MSA/dialect read speech, not CS | CC0, needs Founder account | Not a CS set. |
Gap: no Lebanese CS corpus found. The Founder's own labelled dev clips (`quarantine/dev/LABELS.csv`, ADR-0022) are the only Lebanese in-domain reference and are tiny (10 clips).

## 5. Recommendation: top 2 for a future EXP (not preregistered here)
1. **Whisper large-v3-turbo (faster-whisper int8) as the control**, with three decoding arms: auto-language, forced-ar, and prompt with expected Latin terms. Reason: free, CPU, word timestamps (needed by the MILP cutter), and the Casablanca result tells us the failure mode to measure (Latin words transliterated or dropped).
2. **Cohere Transcribe Arabic (~2B, Apache-2.0)** as the challenger. Reason: only CPU-plausible open model with a 2026 Arabic-dialect result that beats Whisper-v3 on public sets and explicitly targets Ar-En CS. Blockers to resolve BEFORE EXP prereg: (a) HF login + terms acceptance = Founder action; (b) CPU speed UNVERIFIED (~2B on 2 cores may be slow; a timing probe on 60 s of audio is a cheap pre-step); (c) no timestamps, so cutting needs forced alignment = new dependency, T2 proposal not an add; (d) ~2B download size vs the 2 GB rule (weights size not confirmed).
Runner-up: Jais-ASR if a GPU tier is ever approved.

Suggested EXP design hooks (for the prereg author, not decisions): primary metric PolyWER-style multi-reference WER plus a separate "Latin-token recall" (fraction of reference en/fr words emitted in Latin script); references by blind human transcription (EXP-001 lesson); test set = Founder dev clips plus a public CS slice (Casablanca CS segments if licence allows, else CAFE-small for Ar+Fr); kill thresholds set before running. Do not generalise Egyptian/Emirati/Algerian results to Lebanese without a Lebanese arm.

## 6. Open questions
1. Founder: willing to accept the Cohere HF terms (login)? Agents must not.
2. Casablanca and ArzEn licence terms, to be confirmed on their project pages.
3. Do the Founder's actual Shorts CS mostly en or fr? (decides priority of CAFE vs Ar-En sets).
4. Paywall/PDF list for the Founder: none required so far; PolyWER and ACL-2025 full texts are open access (ACL Anthology) but my fetch tool could not read their PDFs, so Sections "Results" of 2024.findings-emnlp.356 and 2025.acl-long.1427 are the parts worth reading.

## 7. Search log (all web queries, 2026-11-28)
1 "Arabic English code-switching speech recognition benchmark open model WER ArzEn Whisper 2024 2025" · 2 "Arabic French code-switching ASR Maghrebi dataset Whisper fine-tuned" · 3 "CAFE code-switching Algerian ... Whisper arXiv" · 4 "ArzEn speech corpus ... licence" · 5 "Arabic English code-switching ASR 2025 2026 open model ... CPU" · 6 "Mixat Emirati-English ... Whisper WER". (Also mirrored in `company/positions/02-research/SEARCH_LOG.md` by the Operator if desired; not written here because it is outside OWNED PATHS.)
