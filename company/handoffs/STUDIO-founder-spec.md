# Studio prototype: Founder spec (verbatim)
<!-- Pasted by the Founder into the Operator session on 2026-11-28 (two blocks: sections 1-6, then section 7).
     Recorded verbatim so every brief can point to it instead of paraphrasing (OPERATING_MODEL §3, field 3).
     Section 7 overrides wording in 1-6 such as "exactly", "must use X" or fixed preset lists, EXCEPT 7H (Fixed Guardrails).
     Operator interpretations live in company/decisions/ADR-0027-studio-prototype-build.md, not here. -->

BUILD: "Studio" prototype — a simple, good-looking web app matching the Founder's sketch.
Tier T2 per feature, BUILD MODE + 10× rule. Every edit stays edit-as-code: each tool = an operation on timeline.json,
validated, versioned, undoable. Heavy processing (segmentation, lighting, audio) is cached per source hash + settings.
Branch: proto/studio. Runs in the Codespace: `make studio` → open forwarded port (public) on phone and laptop.

1) UX & UI SPEC (creative-lead writes docs/STUDIO_UX.md first, ≤1 page, then engineering builds exactly that)
- Two tabs at top: "Edit my video" | "Create for my page". Language toggle EN / عربي (full RTL layout in Arabic).
- Layout (desktop/tablet): LEFT = phone-frame preview (9:16) with play/pause and scrubber;
  RIGHT = vertical toolbar of tool cards (icon + label), exactly as in the sketch order.
  BOTTOM = timeline strip (clips as blocks) + Undo / Redo + version chips + "Export".
- Mobile: preview on top, tools become a horizontal scroll of cards; tapping opens a bottom sheet.
- Each tool opens a small panel: 2–4 clear choices (presets) + one slider max + "Apply". After apply, show a one-line
  "What I changed and why" note and keep the previous version one tap away.
- Visual style: clean, dark-on-light, rounded cards, 8px spacing grid, Inter + Noto Sans Arabic, high contrast,
  large touch targets (≥44px), friendly empty states, progress bar for any job > 2 s, plain-language errors.
- No sign-up; a project = upload → work → export. "Beta" badge on medium features; avatar = "Coming soon" card.

2) ARCHITECTURE
- Backend: FastAPI app in app/ wrapping existing src/ (ingest, edit ops, validator, recipes, render, cost).
  Endpoints: POST /projects (upload), GET /projects/{id}, POST /projects/{id}/ops (apply op), POST /undo, /redo,
  POST /preview (low-res 540x960 fast render, cached), POST /export (1080x1920 MP4), POST /create/* (create tab).
  Jobs run in a simple background worker with progress polling. Usage + cost logged via src/cost.
- Frontend: plain HTML/CSS/JS (or Vite + vanilla/Preact if needed) in app/web/; no heavy framework.
- Preview strategy: server-rendered low-res preview from the SAME render path as export (identical captions).
- All third-party assets (sounds, fonts, background images, logo templates) must have a licence row in DATA_RIGHTS.md.

3) "EDIT MY VIDEO" TOOLS (in sketch order)
 a. Enhance lighting: measure average brightness/contrast; presets Auto / Brighter / Warm / Cool + strength slider;
    FFmpeg eq/curves + light denoise (hqdn3d). Before/after toggle.
 b. Change background (Beta): person segmentation (MediaPipe Selfie Segmentation, Apache-2.0, CPU); options Blur /
    Solid colour (brand colour) / Image (upload or 6 free-licence backgrounds). Limit 30 s; cache mask per clip.
 c. Voice-over: record in browser (MediaRecorder) over the preview, or upload audio; auto-duck original audio under
    the voice; option to replace audio. (TTS = later; leave a disabled "AI voice — coming soon" option + email capture.)
 d. Remix: show 3–5 recipe cards that fit the footage (from src/recipes); tap = re-compile to a new version;
    "Shuffle style" button changes caption/zoom/pace preset without changing cuts.
 e. Zoom in / zoom out: punch-in, slow push-in, pull-out, Ken Burns; tap on preview to set the moment, or "Auto"
    (on emphasis words / cuts). Extend add_zoom; add zoom_out.
 f. Effects (sound): 20 CC0/free-licence SFX (whoosh, pop, ding, swoosh, click, impact…); "Auto" places them on cuts,
    zooms and text pops at tasteful volume; manual: tap a moment + choose a sound. New op add_sfx.
 g. Animation: caption animations (pop, word-by-word highlight, fade, slide up, typewriter) + animated text overlay
    (title, price tag, call-to-action) with 3 positions inside safe zones. Arabic/mixed text must render correctly
    (reuse EXP-008 font pair + majority-script direction).

4) "CREATE FOR MY PAGE" TOOLS
 a. Logo → 3 s animated video: upload PNG/SVG logo + pick brand colour; 5 templates (pop, reveal, glow, slide, spin)
    with optional sound sting; outputs 1080x1920 and 1080x1080. Deterministic, no AI. Requires still-image support in renderer.
 b. Ideas based on trends: inputs = business type, audience, language, platform. Claude (via src/llm with prompt caching,
    hard cap per request) returns 5 ideas, each citing an entry from company/intel/TREND_LIBRARY_v0.json
    (curated, dated; label in UI: "Based on curated trends, updated weekly"). Each idea has "Create this" →
 c. Content creation: for an idea → hook, 15–30 s script (Arabic/English/mixed), shot list with filming tips,
    caption + hashtags; plus "Make a video from my photos" (photos_to_video recipe) using uploaded images.
 d. Avatar: "Coming soon" card explaining the feature + email waitlist (fake door). No implementation.

5) PARALLEL WORK (≤ 7 agents, owned paths, separate worktrees, integrate in order 1→7)
 1 creative-lead: docs/STUDIO_UX.md + UI copy EN/AR + icon list (no code)
 2 engineering: app/ backend + job worker + preview/export endpoints + undo/redo (wires existing ops)
 3 engineering: app/web/ frontend per STUDIO_UX.md (responsive, RTL, accessibility)
 4 engineering: lighting + zoom_out/Ken Burns + caption/text animations (src/edit, src/render)
 5 engineering: background (segmentation + cache) + voice-over mixing/ducking + add_sfx (src/fx/, src/audio/)
 6 engineering: still images + logo templates + photos_to_video (src/render/stills, src/create/logo/)
 7 product+engineering: ideas + content creation (src/create/ideas, prompts with caching) + TREND_LIBRARY_v0.json
   (20 curated entries with source links/dates) + waitlist capture (avatar, AI voice)
 Assets: assurance-lead verifies every licence before merge.

6) ACCEPTANCE (demo script the Founder will run on a phone)
 - Upload a 20–30 s talking clip → Enhance lighting (Auto) → Change background (Blur) → Animation (word highlight)
   → Zoom (Auto) → Effects (Auto) → Remix (another recipe) → Undo twice → Export 1080x1920. Total ≤ 10 min, no errors.
 - Arabic clip: captions correct (connected letters, right-to-left, mixed English words placed right).
 - Logo PNG → 3 s video in both sizes. Ideas → "Create this" → script + shot list in Arabic and English.
 - Avatar + AI voice cards collect emails. Every action shows a "what changed and why" line and is undoable.
 - Performance: preview ≤ 15 s for a 30 s clip on the Codespace; background removal ≤ 2 min for 30 s (Beta).
 - Costs logged: Claude calls only in Ideas/Content, cost per request shown in the admin log.
 - Tests for every new op (validator + render), ruff clean, CI green. One assurance-lead review at the end.
 Update TRACKER.md (new epic "E15 Studio prototype" with these tasks + evidence) and run tools/tracker.py --check.
 Report: screenshots of both tabs (EN + AR), demo video link (out/, git-ignored), what's Beta, tokens used.

7) AMPLIFIERS — FREEDOM OF CHOICE + CREATIVE IMPROVEMENT
This section overrides any wording above such as "exactly", "must use X" or fixed preset lists, EXCEPT the Fixed Guardrails.

A. INTENT OVER INSTRUCTION
Every tool and screen above is a DEFAULT, not a mandate. What must be achieved is its intent:
 - Edit tab intent: "A non-editor makes their raw clip look professional in under 5 minutes, without learning anything."
 - Create tab intent: "A small business gets ready-to-post content for its page with almost no effort."
 - Each tool's intent = the outcome a user feels (e.g. lighting: "I look good and clear"; effects: "it feels alive, not cheesy").
You may change HOW (library, preset names, layout, interaction, number of options) if your choice serves the intent better.

B. BETTER-IDEA CLAUSE
If you find a better approach than the spec (simpler, faster, cheaper, more delightful, more reliable), take it when:
 1. it still meets the Fixed Guardrails,
 2. you compared it with the spec option on at least one measurable criterion (time, steps, quality rating, cost, size),
 3. you log it in docs/STUDIO_DECISIONS.md: what the spec said → what you chose → why → evidence → how to revert.
Disagreeing with the spec is welcome; silently ignoring it is not.

C. EXPLORATION BUDGET (~15% of each agent's budget)
Each agent may spend up to 15% of its tool-call budget exploring one "wow" improvement inside its area, e.g.:
 - lighting that adapts per scene instead of one global setting
 - background options matched to brand colours automatically
 - sound effects chosen by the moment's emotion (reveal, joke, price) rather than at random
 - animation styles that follow the speaker's rhythm
 - a "Make it pop" one-tap button that combines several tools intelligently
 - remix that explains each style in one line ("faster cuts, bold captions — good for promos")
Ship the wow idea behind a feature flag labelled "Lab" if it isn't fully reliable.

D. TWO-OPTIONS RULE FOR KEY UX DECISIONS
For the main layout, the tool panel interaction, the undo/history pattern and the export flow: sketch or prototype
2 alternatives, judge them against the UX intent (fewest taps, clearest feedback, Arabic/RTL quality), pick one,
and record the comparison in STUDIO_DECISIONS.md. creative-lead has the final say on look and feel.

E. LEARN FROM THE MARKET, DON'T COPY IT
Use company/intel/ (competitor pain points, pricing) to make choices that remove frustrations users already have:
slow processing, hidden credits, paying to export, hard cancellation, wrong-language captions, clutter.
Turn at least 3 known competitor pain points into explicit design choices and name them in STUDIO_DECISIONS.md.

F. PROPOSE BEYOND THE SKETCH
Each agent may propose up to 2 new features not in the sketch → docs/IDEAS_BACKLOG.md, each with: user problem,
1-line solution, rough cost (hours/tokens/$), expected value, 10× ROI estimate, smallest test. Do not build them
unless ROI ≥ 10× AND the cost fits inside your exploration budget; otherwise the Founder chooses later.

G. CREATIVE CRITIQUE ROUND (one iteration)
Before final review, creative-lead runs a critique on the working prototype (EN + AR, phone + laptop) using:
clarity, delight, speed perception, consistency, accessibility, Arabic correctness, "would I show this to a friend?".
Top 5 issues get fixed in one pass. Before/after screenshots go in the report.

H. FIXED GUARDRAILS (never traded for creativity)
 - Edit-as-code: every change = validated, versioned, undoable timeline operation.
 - Licences recorded for every asset; no scraped or unlicensed content.
 - Budgets: tool-call caps per agent; Claude API only in Ideas/Content with the per-request cap; no new paid services.
 - Honesty: Beta / Lab / Curated / Coming soon labels wherever something is partial; no fake capability.
 - Arabic + mixed-language text renders correctly in every tool that shows text.
 - Privacy: uploads stay in the project folder; retention rule as decided by the Founder.
 - Acceptance criteria in section 6 still must pass (alternatives must meet or beat them).

I. REPORT ADDITIONS
Add to the final report: the 3 best decisions that deviated from the spec (with evidence), the Lab features and how
to try them, the top 5 ideas from IDEAS_BACKLOG.md ranked by ROI, and anything you think the Founder's sketch is
missing from a user's point of view.
