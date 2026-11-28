# S-10 Research: on-device Whisper, WebCodecs limits, smart rendering
Author: research-lead · Date: 2026-11-28 · Tier T2 · Access date for every link: 2026-11-28
Evidence scale: E0 anecdote/forum · E1 vendor/official doc claim · E2 primary measurement by a third party · E3 our own measurement · E4 confirmed on our held-out. Nothing here is above E1 for our setting, except H-0030 (E3, desktop Linux only).
Search queries are listed at the end. Quotes ≤ 1 line. Items marked UNVERIFIED were not confirmed against a primary source.

## 0. Bottom line (decision-relevant)
1. **On-device Arabic ASR is a quality question before it is a speed question.** The browser-feasible models are tiny/base (maybe small). Whisper's Arabic accuracy at those sizes is weak and I could not retrieve the paper's tiny/base/small Arabic number (UNVERIFIED). Community numbers for Whisper **small** are 28% (FLEURS ar_eg, normalised) and 42.7% (Common Voice, 300 clips) [E0-E1]. Dialect Shorts will be worse. Do not promise on-device ASR as the default; keep it as an optional fast draft until EXP-001 / EXP-013 give Arabic WER on our data. Confidence 70%.
2. **WebGPU is now plausible on iOS (Safari 26+) but not proven for our model.** No published iPhone RTF for transformers.js Whisper exists in what I found. The Founder's phone runs of the H-0030 bench are the only evidence that will settle it.
3. **iOS memory is the likeliest failure, not codec support.** Tab kills without an allocation error; ~300 MB reliably usable for wasm in one WebKit report; a Safari 26.2 leak that breaks ONNX models. Pin onnxruntime-web (H-0030 already pins versions).
4. **WebCodecs H.264 video encode is broadly available; AAC audio encode is the gap** (Firefox none, desktop Linux none, Safari only 26+ and with an open first-1024-samples-silent bug). H-0030 already uses Opus for the Linux smoke test. Plan: probe with `isConfigSupported`, fall back to Opus/MP4 or server mux. Also H.264 output is not byte-identical run to run (H-0030), a rules issue for ADR scope, not a research one.
5. **Smart rendering is mostly infeasible for our renderer as designed.** We burn captions (and zoom punch-ins) onto every frame and re-scale/re-fps every clip, so almost no frame is untouched. Stream copy helps only for an intermediate "cut-only" artefact or a caption-less export. Recommendation: do not build smart render for the Short export; consider it only for a later "lossless trim" feature. Confidence 85%.

## 1. On-device Whisper (transformers.js / WebGPU / WASM)

### 1.1 What our own evidence says (H-0030, E3, desktop only)
Source: `company/handoffs/H-0030-return.md` (read first, as required).
- whisper-tiny on **WASM**, 2-core Codespace, no GPU: load 5 056 ms, **RTF 0.473** on an English JFK clip; text matched reference except one comma. Both WebGPU rungs were "skipped: WebGPU unavailable". Linux Chrome has no AAC encoder.
- 1080x1920 30 s H.264 export in browser: 37.96 s (23.7 fps) on 2 CPU cores, no GPU; 720x1280 fallback 58 fps.
- H.264 packets differ between runs (Chrome encoder non-deterministic); Opus audio identical.
- NOT measured: WebGPU, iOS/Safari, AAC, Arabic audio. So the speed numbers are a lower-bound on CPU laptops, not evidence for phones.

### 1.2 External evidence
| Claim | Source | Level | Notes |
|---|---|---|---|
| No published RTF for transformers.js Whisper on iOS Safari was found; Transformers.js benchmark Space measures embedding models, desktop | [HF benchmark Space](https://huggingface.co/spaces/Xenova/webgpu-embedding-benchmark/discussions/3) | E0 (absence) | Absence of evidence in a standard search, not proof |
| WebGPU in Safari: iOS Safari fully supported 26.0+; macOS Safari "partial" 26.x; Chrome Android 158 supported; Firefox desktop disabled by default | [caniuse WebGPU](https://caniuse.com/webgpu) | E1 | Read via summarising fetch; verify on the page before quoting |
| WebGPU vs WASM "up to 100x" is a Hugging Face claim, workload-dependent; article's RTF 1.2 (WASM) vs 0.25 (WebGPU) is **hypothetical, not measured** | [Fora Soft, 2026-06-02](https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/client-side-asr-faster-whisper-wasm-browser) | E0 | Vendor blog; use only as the open question, not a number |
| Remotion's `whisper-webgpu`: "You obviously need a GPU"; ships no speed numbers or browser list; recommends pinning `@huggingface/transformers` | [Remotion docs](https://www.remotion.dev/docs/whisper-webgpu.md) | E1 | Confirms WebGPU path has no CPU fallback in that package |
| whisper.cpp WASM: built for models up to "small"; needs 128-bit WASM SIMD; threaded build needs SharedArrayBuffer (cross-origin isolation headers); memory ceiling 2 GB in the example; Firefox file-load limit 256 MB | [whisper.wasm README mirror](https://sources.debian.org/src/whisper.cpp/1.8.3%2Bdfsg-2/examples/bench.wasm/README.md) and the [HF Space mirrors](https://huggingface.co/spaces/trysem/whisper.cpp-wasm/blob/main/index.html) | E1 (mirrors, older builds) | Check against current upstream README; no RTF figures found |
| Quantised whisper.cpp sizes: tiny 31 MB, base 57 MB, small 182 MB | Fora Soft article above, citing the whisper.cpp repo | E1 | Download size is small; memory and compute are the limits |
| iOS Safari kills the tab instead of failing `memory.grow()`; ~300 MB reliably available to wasm in one report; OS threshold depends on system pressure | [WebKit bug 221530](https://www2.webkit.org/show_bug.cgi?id=221530) | E0-E1 (old bug, iOS 14 era) | Likely better on current iPhones, treat as a risk not a number |
| onnxruntime-web 1.19.0 failed even a tiny model on iOS 17.6.1; 1.18.0 worked; non-SIMD/non-threaded artefacts dropped since 1.18 | [onnxruntime issue 22086](https://github.com/microsoft/onnxruntime/issues/22086) | E0-E1 | transformers.js depends on onnxruntime-web, so pin matters |
| Safari 26.2 memory leak after wasm exits that breaks many ONNX models on iOS 26 (report dated Feb 2026; links onnxruntime issue 26827) | [WebKit bug 304810 search hit](https://bugs.webkit.org/show_bug.cgi?id=304810) (the exact bug number for the report was not confirmed) | UNVERIFIED | Highest-priority item for the phone test: record iOS version |
| Compiled wasm can persist across reloads on iOS, so repeated reloads accumulate memory | [WebKit 221530](https://www2.webkit.org/show_bug.cgi?id=221530) | E0 | H-0030's reload-after-crash design may itself make crashes more likely; ask Founder to fully close the tab between runs |

### 1.3 Arabic transfer (the part that matters for us)
- Whisper paper (Radford et al. 2022) Table 13 reports FLEURS WER per language and size. The table could not be extracted by my fetch tools; **I have no verified tiny/base/small Arabic number**. Paywall not an issue: [arXiv 2212.04356](https://arxiv.org/abs/2212.04356) is open. Next step for whoever has a PDF viewer: read Table 13 and the training-hours figure for Arabic.
- Community zero-shot Whisper **small** on Arabic: 28.02% normalised WER on FLEURS ar_eg (427 samples) [model card](https://huggingface.co/zainab11/whisper-small-ar-fleurs); 42.69 WER on 300 Common Voice clips [model card](https://huggingface.co/lorenzoncina/whisper-small-ar/blob/main/README.md?code=true). Small test sets, uncontrolled normalisation. E0-E1.
- large-v3: 15.1% (Common Voice 15 ar) and 9.6% (FLEURS) as quoted in [arXiv 2406.04512](https://arxiv.org/abs/2406.04512). Large models are not browser-feasible.
- Both are MSA-dominated read speech, not Lebanese dialect with code-switching. Expect a worse number on our data. Not tested.
- Implication: even if tiny/base runs at RTF < 1 on a phone, word accuracy may be below what burned-in captions need. On-device ASR therefore competes with server-side faster-whisper (CPU, free, in our pipeline). Decision that depends on this: whether "on-device" is a product claim. It should stay a hypothesis until EXP-001 measures Arabic WER by model size.

### 1.4 Suggested test (for later, do not lock here)
Needs the Founder's phone runs (H-0030 NEXT step) plus Arabic audio (rights-cleared, EXP-001/013). Primary: P90 RTF on 3 phones for base/q4 WebGPU; secondary: crash step, peak memory hint, iOS/Chrome version. Thresholds must be set by Product from the ADR-0011/M1 demo needs before data. Not preregistered here (out of scope for S-10).

## 2. WebCodecs real-world limits
| Topic | Finding | Source | Level |
|---|---|---|---|
| Support overall | Safari 26.0+ (and iOS Safari) shown as supported; Safari 16.4-18.7 "partial"; Firefox and Chrome shipped | [caniuse WebCodecs](https://caniuse.com/webcodecs) | E1 (via search summary; per-codec rows not retrieved) |
| Per-codec truth is runtime only | MDN: call `isConfigSupported()` before configuring | [MDN Codec selection](https://developer.mozilla.org/en-US/docs/Web/API/WebCodecs_API/Codec_selection) | E1 |
| AAC encode | Not supported in Firefox on any platform, or any browser on desktop Linux; Safari AudioEncoder only from 26 | MDN WebCodecs API / codec selection (same family of pages) | E1 |
| H.264 | "one of the most widely supported" codecs; royalty-bearing in some cases (licence question for a paid product, escalate to Assurance/Founder, not decided here) | MDN Codec selection | E1 |
| Safari open bugs | AAC encoder treats first 1024 samples as silence (open); GStreamer audio decoder reverses/negates timestamps when first chunk is negative (open). 5 more fixed | [Remotion/Mediabunny WebCodecs bugs](https://www.remotion.dev/docs/mediabunny/webcodecs-bugs) | E1-E2 (maintainer tracker) |
| Chrome open bugs relevant to us | Encoder slows drastically when the page re-renders; stops with a long gap before first chunk; "Key frame detection rejects valid non-IDR AVC key frames"; decoder throttled 5-10x on 144+ Hz monitors; Android decoder frames drawn once | same tracker | E1-E2 |
| Firefox open bugs | AVC encoder writes invalid AVCC record on Windows/Linux; timestamp shifts | same tracker | E1-E2 |
| Memory | No primary per-device encoder memory limit found. VideoFrame and encode-queue backlog must be closed/throttled by the app; iOS tab-kill risk in section 1.2 applies | not found | UNVERIFIED |
| Determinism | Chrome WebCodecs H.264 not byte-identical across runs | H-0030 return | E3 (one machine) |

Our renderer implications: (a) browser export is a preview/"fast path", FFmpeg stays the reference renderer; (b) rendering captions through a canvas in the page (as H-0030 does) avoids libass but means Arabic shaping depends on the browser's text engine, which EXP-008 only tested in libass/webfonts; do not claim parity without a visual-diff test; (c) "same input, same bytes" cannot hold for browser output (already raised in H-0030 open question 3).
Risk of this section: caniuse and MDN were read through summarising tools; the Safari AAC and H.264 specifics are the first things to verify on the Founder's iPhones (the bench records `isConfigSupported`).

## 3. Smart rendering in FFmpeg (stream-copy untouched, re-encode cut GOPs)

### 3.1 What exists
- FFmpeg has **no built-in smart cut**. Stream copy `-c copy` snaps to keyframes; frame-accurate needs re-encode. The manual recipe (re-encode head to next keyframe, copy middle, concat) is described in forum/mailing-list posts. In the 2025 ffmpeg-devel thread the maintainer reply is "clean patch welcome" and points to edit-list rendering as the proper fix: [ffmpeg-devel 2025-07](https://ffmpeg.org/pipermail/ffmpeg-devel/2025-July/346918.html). E1 (primary mailing list, but a request, not documentation).
- The concat demuxer: "All files must have the same streams (same codecs, same time base, etc.)"; with inter-frame codecs `inpoint`/`outpoint` can emit extra packets near cuts, so decoded output can include frames outside the range: [FFmpeg formats docs](https://ffmpeg.org/ffmpeg-formats.html). E1 primary.
- Third-party tools implement it: LosslessCut "Smart Cut" (experimental; re-encodes the broken GOP at the cut start) [DeepWiki page; fetch returned HTTP 429, so only the search snippet was seen, UNVERIFIED]; `smartcut` (MIT, PyAV, H.264/H.265/VP9/AV1/MPEG-2, **no longer maintained as of Feb 2026**, no benchmark figures; changelog mentions high memory with large GOPs and H.264 NAL bugs): [skeskinen/smartcut](https://github.com/skeskinen/smartcut). E1-E2.

### 3.2 Feasibility for our renderer
Facts from `src/render/__init__.py` (read 2026-11-28): the renderer builds one `filter_complex` that does `fps` -> `trim` -> `setpts` per clip, `concat`, burns ASS captions, applies zoom crops, and encodes `libx264 -crf 20 -pix_fmt yuv420p` at 1080x1920.
| Requirement for stream copy of a segment | Our case | Verdict |
|---|---|---|
| Frames unmodified (no filter) | Captions are burned into every frame that has text; zoom edits crop+scale; canvas scale to 1080x1920 and fps conversion happen on every clip | Fails for captioned frames, and for any source that is not already 1080x1920 at the canvas fps |
| Same codec params across segments (concat) | Mixed sources (phone footage, different clips) usually differ | Fails unless all sources are normalised first |
| Cut on a keyframe or re-encode the head GOP | Cuts are at transcript word/sentence boundaries, not keyframes | Needs per-cut head re-encode |
| Audio | We re-cut and concat audio and add silence padding | Audio is cheap to re-encode; not the bottleneck |
| Determinism | Re-encoded + copied mix still deterministic with fixed libx264 settings (single thread), but the copied GOP carries source encoder settings | UNVERIFIED, not tested |
Where it could help: (1) a **caption-less intermediate** (cut-only proxy) when the source is already H.264 at the target size, then burn captions in a second pass, but the second pass re-encodes everything, so no time saved for the final file; (2) a hypothetical "lossless trim, no captions" export. For 30-60 s Shorts the full re-encode is already short (preset veryfast, CPU). H-0030's data say a browser re-encode is ~38 s for 30 s on 2 cores; I did not locate FFmpeg-side timings in this brief and did not measure.
Quality angle: re-encode at CRF 20 loses a generation; copied GOPs avoid it, but burned captions defeat this.
Recommendation: **do not build smart render for the Short export.** If the Founder wants it for a future "trim only" feature, propose a small T2 engineering spike with a preregistered check: (a) copied segments bit-identical to the source packets (ffprobe packet hash), (b) joins decode without frame drops (`ffmpeg -xerror -f null`), (c) A/V sync within one frame at each join, on H.264 High from phones (open GOP / B-frame cases).

## 4. Confidence and gaps
| Claim | Confidence | Why not higher |
|---|---|---|
| Smart render does not fit captioned-Short export | 85% | Derived from reading our code and FFmpeg docs; no experiment |
| iOS memory is the main on-device risk | 60% | Evidence is old bug reports plus one Feb 2026 report I could not trace to its bug number |
| Whisper tiny/base Arabic is too weak for captions without a check | 70% | I could not read the paper's Table 13; community numbers are small-set |
| WebGPU Whisper on iOS 26 works at RTF < 1 | unknown | No evidence; first data will be Founder phone runs |
| WebCodecs AAC on Safari 26 usable | 50% | Open "first 1024 samples silent" bug; MDN text conflicts internally |

Not covered (budget): Android Chrome WebGPU Whisper numbers; Moonshine as a smaller model (Fora Soft cites a 5x compute claim, E0); Safari WebCodecs per-codec table; whisper.cpp upstream RTF.

## 5. Founder/Operator asks
1. Phone runs of `bench/` (H-0030), record iOS version, fully close the tab between runs, paste "Copy results".
2. Optional paywall-free read: Whisper paper Table 13 (arXiv 2212.04356, open access): Arabic WER for tiny/base/small. No LAU access needed.

## Search log (queries, all 2026-11-28)
1. transformers.js Whisper WebGPU real-time factor benchmark mobile Safari iOS
2. whisper.cpp WASM browser limitations memory 2GB threads SIMD performance
3. WebCodecs VideoEncoder Safari support H.264 AAC AudioEncoder caniuse
4. ffmpeg smart rendering stream copy cut keyframe re-encode only GOP boundaries lossless cut
5. Whisper tiny base small Arabic WER Common Voice FLEURS paper table
6. iOS Safari WebAssembly memory limit tab crash large model onnxruntime-web mobile
Fetches: Remotion WebCodecs bugs, caniuse WebGPU, Fora Soft article, Remotion whisper-webgpu, smartcut repo, ffmpeg-devel 2025-07 thread, FFmpeg formats docs, arXiv 2212.04356 (binary, unreadable), DeepWiki lossless-cut (HTTP 429, not retried).
