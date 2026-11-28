# Competitor intel: Arabic / MENA video editing and captioning (S-07)
Author: product-lead · Brief: S-07 (ADR-0026) · Access date for every link: 2026-11-28 · Milestone: M1
Evidence grade: all of this is E0/E1 for business purposes (vendor marketing pages, press releases, search summaries via an automated page summariser). Nothing here is a measured test. Items not read on a primary page are labelled UNVERIFIED. Quotes are limited to one line per source.

Method note: 19 tool calls; official pages where they loaded; no scraping, logins or terms accepted. Trustpilot data is the headline summary only (no theme counts are published on the page).

## 1. Landscape table

| Tool | Type | Arabic claim | Dialect claim | RTL caption rendering | Price (as read) | Source |
|---|---|---|---|---|---|---|
| Submagic | Short-form caption/clip tool (global) | Lists a generic "Arabic" subtitle generator page | None on languages page (generic Arabic only) | Not mentioned on pricing or languages pages; a rival's comparison page says unsupported (UNVERIFIED, competitor-authored) | Starter 12 EUR/mo (15 captioned videos, 2 min max), Pro 19 EUR/mo (40 videos, 5 min), Business 27 EUR/mo (100 videos, 30 min), yearly billing as shown | https://www.submagic.co/pricing ; https://submagic.co/languages-supported ; https://srtgen.pages.dev/en/compare/submagic |
| CapCut | Mass-market editor (ByteDance) | Auto captions cover Arabic (vendor page and third-party FAQ) | Not named on any official page I could read (UNVERIFIED; one third-party FAQ says weaker on dialect) | Not stated (UNVERIFIED) | Pro 34.99 EUR/mo or 349 EUR/yr, Ultra 68 EUR/mo, as shown in EUR, "for reference only", varies by region | https://www.capcut.com/pricing ; https://www.capcut.com/resource/translate-videos-to-arabic ; https://flowith.io/blog/capcut-desktop-pro-2026-faq-cloud-storage-auto-captions-commercial-use |
| Kapwing | Web editor | "over 100 languages", "99% accuracy" claim, hardcoded subtitles on export | Page does not mention dialects | Page does not mention RTL | Free tier has watermark and minute cap; Pro price not on that page | https://www.kapwing.com/subtitles/video/Arabic |
| Captions (Mirage) | Mobile short-form editor | Arabic is on its captions language list; store listing says 91+ languages | Not distinguished in docs I saw (UNVERIFIED) | UNVERIFIED | Not read | https://captions.ai/help/docs/captions/add-captions ; https://apps.apple.com/us/app/captions-ai-short-form-video/id1541407007 |
| OpusClip, Descript | Clip / editor | Previously logged as no Arabic/RTL support (our H-0021, E1) | none | none | see COMPETITORS.md / H-0021 | company/handoffs/H-0021-return.md |
| Soniox app | Speech-to-text app (not an editor) | Arabic captioning page | MSA, Egyptian, Gulf, Levantine, Maghrebi listed | n/a | Free credits weekly; paid prices not on page. Page is written around meetings, no video upload or SRT export mentioned | https://soniox.com/soniox-app/for/content-creators-social-media-captions-in-arabic |
| Fenek AI (Kanari AI, UAE) | Dialect transcription and subtitling | Arabic + English, incl. code-switched sentences | "estimated 30 dialects across 20+ MENA countries" (2023 launch claim; no accuracy figures) | UNVERIFIED | Not stated in source | https://www.menabytes.com/fenek-ai-mena-speech-recognition-dialectal-languages/ |
| POPCORN Studio AI (Dubai) | AI ad generation from product link (not a footage editor) | Arabic-first, native Arabic lip-sync | Saudi (Hijazi, Najdi, Riyadhi, Northern), Egyptian (Cairene, Alexandrian, Nubian, Sa'idi), Moroccan, Amazigh. No Levantine named | n/a | Not stated. Raised $1M pre-seed (Oct 2026), expanding UAE, KSA, Egypt | https://www.zawya.com/en/press-release/companies-news/popcorn-attracts-over-2-800-users-in-its-first-15-days-x9hj0pso ; https://www.wamda.com/ar/2026/10/popcorn-ai-studio-secures-1-million-expand-ai-powered-filmmaking-platform |
| Bith.AI (Jordan) | Text-to-video generator | Transcription 50+ languages incl. Arabic, "88 percent" accuracy | None named | UNVERIFIED | Waitlist only (June 2023); current status UNVERIFIED | https://www.jordannews.jo/Section-129/Technology/Bith-AI-Empowering-video-content-creators-in-Jordan-and-beyond-29430 |
| Speak AI, Sonix, VideoCaptions.ai, Happy Scribe | Transcription / subtitle vendors | Arabic offered; VideoCaptions.ai says MSA is best, dialects lower accuracy | Speak AI sells per-country pages (Saudi, UAE, Egypt); VideoDubber offers dialect targets for translation only | Sonix help says RTL alignment unsupported | Speak AI about $0.025/min (Saudi page; Egypt page implies about $0.033/min, units inconsistent); Happy Scribe from $2.25/min (human) | https://speakai.co/how-to-create-arabic-saudi-arabia-captions/ ; https://www.videocaptions.ai/captions-in/arabic ; https://help.sonix.ai/en/articles/12329367-why-doesn-t-right-to-left-text-like-arabic-or-hebrew-align-properly-in-transcripts-or-subtitles ; https://www.happyscribe.com/professional-subtitling/arabic |

## 2. Dialect claims: what is actually claimed
- Gulf / Saudi: claimed by Soniox (speech-to-text) and POPCORN (generation). No captions-plus-editing tool I read names a Gulf dialect.
- Egyptian: claimed by Soniox, POPCORN, Speak AI Egypt page. VideoCaptions.ai says Egyptian has the strongest dialect support among Arabic variants (vendor claim, UNVERIFIED).
- Levantine / Lebanese: named only by Soniox (listed as "Levantine Arabic") and by Fenek's broad "30 dialects" claim. POPCORN does not list it. No competitor read names Lebanese. This is our persona P1/P2 dialect; the finding is a gap in claims, not proof that tools fail on it (no test run, E0).
- No source provided a dialect-level accuracy number or a short-form vertical test. All dialect accuracy statements are vendor claims.

## 3. Pricing reference points (all E0 for willingness-to-pay)
- Caption-and-clip tools cluster at roughly 12-35 EUR/month with per-video count caps (Submagic Starter 15 videos, 2 min max each). Source: Submagic pricing page above.
- Ad generators price per ad: AdKraft about $3/ad (see COMPETITORS.md).
- Pure Arabic transcription is cheap per minute (about $0.03/min, Speak AI) versus human subtitling at $2.25/min (Happy Scribe).
- Implied anchor for the fake door: a Starter-like cap of 15 videos/month at about 12 EUR is Submagic's entry point. Our local-render cost per Short is near zero per UNIT_ECONOMICS, so price is a choice, not a constraint. The number is unvalidated.

## 4. Complaint themes (public pages only, small samples)
Sample sizes stated; no scraping; these are headline summaries, not tallies.
- Submagic, Trustpilot: 4.5/5 from 867 reviews (87% five-star, 7% one-star). Visible one/two-star themes: billing and cancellation friction, unexpected charges, glitches requiring rework, slow support. No Arabic/RTL reviews visible; all English. Source: https://www.trustpilot.com/review/submagic.co . Sample: only the reviews shown on the first page, no counts per theme.
- Kapwing, Trustpilot: displayed 1.8/5 from 1,375 reviews; the page's own star percentages (75% five-star) contradict the score, so treat the figures as unreliable. Visible themes: broken/glitched exports, credits consumed by failed attempts, watermark and one-minute free cap, hard cancellation, slow support, one transcription/translation error report. No Arabic/RTL mention. Source: https://www.trustpilot.com/review/kapwing.com . Sample: first page only.
- RTL subtitle failures are a recurring cross-tool pattern (punctuation on the wrong side, reversed text) in Premiere Pro, Plex, Infuse, Kdenlive forums; no Submagic-specific complaint was found. Source: https://community.adobe.com/t5/premiere-pro/srt-import-with-right-to-left-language-e-g-hebrew-arabic-text-is-reversed/m-p/11909031 ; https://forums.plex.tv/t/subtitle-arabic-big-problem-rtl-vs-ltr-display/599332 . Anecdotal, n=handful of threads.
- Gap in the data: I found zero public complaint threads specifically about dialect accuracy in short-form tools. Absence of evidence, not evidence of absence (E0).

## 5. Gaps nobody appears to serve (hypotheses, E0)
1. Levantine/Lebanese named support in a captions-plus-editing tool (only a speech-to-text app and a 2023 dialect transcriber claim it).
2. Correct RTL caption styling (punctuation, mixed Arabic/English/numbers) in short-form tools: no tool's official page I read claims it.
3. Edit-from-own-footage for Arabic Shorts: the funded regional entrant (POPCORN) generates ads from product links; Bith.AI is text-to-video. None edits creators' existing footage.
4. Auditable, re-editable edit (timeline file) with text instructions for Arabic: no competitor read exposes this.
5. Arabic and English code-switching in captions: claimed by Fenek (2023); no short-form editor claims it.

## 6. Implications for us (mapped to wedge)
1. Arabic Shorts: lead the M1 demo with a Lebanese/Levantine clip and correct RTL captions; that is the one place no competitor claims anything. Serves P1 and P2. Kill signal: if EXP/ASR results (E1) show our Levantine WER is not clearly better than a free baseline, drop the dialect claim from copy.
2. Do not market "supports Arabic": Submagic, Kapwing, CapCut and Captions already say it. Market only what we can show side-by-side on the same clip: dialect words and RTL punctuation. Needs a one-time comparison run on P1's real clips (Founder minutes, about 30, plus free-tier runs of 2-3 competitors; no paid calls).
3. Timeline-as-code: competitors sell captioned output; none sells a re-editable edit. Position it as "change one line, re-render free", valuable for P2 weekly repeat edits. Untested with any user (E0); validate in the M6 interviews and the fake door, not before.
4. Cheap: the visible anchor is about 12-19 EUR/month with 15-40 videos/month caps and cancellation complaints. Our wedge is no per-video cap and trivial cancel, not a lower sticker price; test it in the fake door (H-0031 copy). WTP remains E0.
5. Watch POPCORN: funded ($1M pre-seed), Arabic-dialect-first, expanding UAE/KSA/Egypt. Different job today (ads from product links, closest to P3 not P1/P2). Re-check each milestone; escalate if it adds footage editing.

## 7. Cost line
This intel: about 19 tool calls, no paid API, about 0 Founder minutes to produce; about 30 Founder minutes recommended to eyeball the Submagic/CapCut pricing pages and run one Levantine clip through two free tiers.

## 8. Unverified / to confirm
- CapCut and Captions dialect handling, VEED Arabic (search returned nothing on VEED), Descript/OpusClip current Arabic status.
- Submagic RTL support (only a competitor-authored page claims it is missing).
- Submagic languages page says "118 languages" in the headline but lists 49; do not quote either number.
- Soniox, Fenek and POPCORN pricing: not published on pages read.
- Fenek current product status (source is a 2023 launch article).
