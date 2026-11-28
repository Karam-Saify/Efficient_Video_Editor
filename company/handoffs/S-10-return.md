# RETURN S-10 (on-device research) · research-lead · 2026-11-28
STATUS: PARTIAL (all done-when items met; two evidence gaps stated honestly)

SUMMARY:
- On-device Arabic ASR is a quality risk first: browser-sized Whisper (tiny/base/small) is weak on Arabic (community small: 28% FLEURS, 43% CV); paper Table 13 could not be read (UNVERIFIED).
- No published iPhone WebGPU Whisper RTF exists; iOS memory kills and an iOS 26.2 ONNX leak are the likeliest failures. WebCodecs: H.264 fine, AAC is the gap (Firefox, Linux, Safari bug).
- Smart render (stream copy) does not fit our renderer: captions, zoom, scale and fps filters touch every frame. Recommendation: do not build for Shorts export.

ARTIFACTS: company/intel/research/on_device_and_render.md; this file.
EVIDENCE: H-0030 return read first; src/render/__init__.py read (filter_complex, libx264 crf 20); 6 searches + 9 fetches logged in the artifact; every external claim has link and access date 2026-11-28; ~22 tool calls of 40.
DEVIATIONS: none. Search tool summaries stood in for some primary pages (caniuse, MDN, DeepWiki returned 429); flagged in the artifact.
OPEN QUESTIONS:
1. Founder: phone runs of bench/ (record iOS version, close tab between runs).
2. Someone: read Whisper arXiv 2212.04356 Table 13 Arabic row (open access).
3. Assurance/Founder: H.264 royalty question for a paid product (UNVERIFIED, flagged only).
CONFIDENCE: Medium-low on on-device claims (E0-E1), high (85%) on smart-render infeasibility.
ROI NOTE: cost ~22 tool calls, no money; value: avoids building smart render (est. days of engineering) and stops an on-device-ASR promise before Arabic WER is known.
