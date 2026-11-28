# RETURN S-08 (cs-asr)
- **STATUS:** DONE (PARTIAL on two items: PolyWER/ACL-2025 full text unreadable; some licences UNVERIFIED)
- **Summary:** (1) Vanilla Whisper fails on CS (Casablanca: Whisper-v3 WER 90.9 on CS segments, no Latin words emitted). (2) 2026 open models (Cohere Transcribe Arabic 2B, Jais-ASR 6B) claim CS but evidence is vendor-only; Jais needs GPU. (3) No Lebanese CS data exists publicly; CAFE (CC BY 4.0) is the only open Ar+Fr set. (4) Recommended EXP pair: Whisper large-v3-turbo control vs Cohere Transcribe Arabic challenger. (5) Blockers for challenger: HF terms (Founder), no timestamps, CPU speed unknown.
- **Artifacts:** company/intel/research/code_switching_asr.md
- **Evidence:** E1 literature; all links with access date 2026-11-28 in the artifact; 22 tool calls.
- **Deviations:** SEARCH_LOG.md not updated (outside OWNED PATHS); queries listed in artifact §7. LOG.md entry not appended for the same reason; Operator to add. No git actions.
- **Open questions:** Founder to accept Cohere HF terms?; Casablanca/ArzEn licences; fr vs en share in Founder's Shorts; forced-alignment dependency (T2 proposal needed).
- **Confidence:** medium on Whisper failure mode (peer-reviewed), low on 2026 model claims (vendor).
- **ROI:** cost ~22 calls, no spend; value: removes a guess from EXP design and avoids a GPU-only dead end.
