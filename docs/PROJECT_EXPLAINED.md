# Video-as-Code, explained simply

*Written 2026-11-29 for a reader with no technical background. Every number has its source file in brackets.*

## 1. In one paragraph

Video-as-Code is a video editor for short vertical videos ("Shorts"), made first for Arabic-speaking creators who mix Arabic with English or French. You upload a clip. The tool cuts the dead air, adds readable captions, fixes the lighting, adds zooms, and exports a phone-sized video. The trick is that the computer never edits pixels by guessing. It writes a small text file that describes the edit, checks it, and then a reliable video engine follows it. This keeps the cost very low and the result predictable. Today it is a working prototype called the **Studio**, not a public product.

## 2. The problem we solve

- **Editing takes time.** Cutting pauses, adding captions and fixing light can take an hour for one minute of video.
- **AI editors are expensive.** Many send your whole video to a large AI system, which costs money for every video.
- **Arabic is badly served.** Arabic letters join together and read right to left. Many tools break the letters or put mixed Arabic-English words in the wrong order.
- **Creators mix languages.** A Lebanese creator may say "هيدا c'est parfait" in one sentence. Most tools assume one language.

## 3. How it works, simply

Think of a cooking show. The **edit file is a recipe**. The **video engine is the cook**. The cook only does what the recipe says, and a **food inspector** checks the recipe before cooking starts.

1. **Upload.** You add a clip and tick a consent box (in progress).
2. **Listen.** Speech recognition writes down every word with its exact time.
3. **Plan.** Fixed rules find pauses and filler words and decide what to cut. Code does all timing maths.
4. **Write the recipe.** The plan is saved as a small text file (the "timeline").
5. **Check.** A checker rejects any recipe with impossible times or features the engine cannot do.
6. **Cook.** The video engine builds a quick preview, then the full 1080×1920 export.
7. **Adjust.** You change captions, lighting or zoom. Each change is a small edit to the recipe, so it can be undone.

```
 your clip -> words + times -> edit plan -> checker -> video engine -> your Short
                                  ^                         |
                                  +---- your changes <------+
```

## 4. Features

"Works" below means it works on our test clips. The sprint rule says a feature only counts as finished after it works on 3 real clips, English and Arabic [company/decisions/ADR-0029-mvp-sprint-10-dec.md]. **No feature has passed that test yet** [company/state/TRACKER.md].

| Feature | What the user gets | Status | What powers it |
|---|---|---|---|
| Upload | Add a clip up to 60 s | Works (1 clip) | Rules |
| Consent checkbox | Clear agreement before upload, EN + AR | In progress | Rules |
| Transcription | Every spoken word, with times | Works in English; Arabic weak | Speech recognition |
| Auto edit | Pauses and fillers removed | Works (1 clip) | Rules |
| Readable captions | Outline or box, safe position | In progress | Video engine + rules |
| Auto contrast | Dark text on bright backgrounds | In progress | Rules |
| Word highlight and pop | Words light up as spoken | In progress | Video engine |
| Caption editor | Fix any wrong caption word or time | In progress | You (human check) |
| Lighting | Auto / Brighter / Warm / Cool | Works (1 clip) | Rules + video engine |
| Zoom | Punch-in on key moments | Zoom in works; zoom out not yet | Rules |
| Remix | Same clip in other styles (recipes) | Works (1 clip) | Rules |
| Undo / redo | Step back and forward | Works | Rules |
| Export | Full-size phone video | Works (1 clip) | Video engine |
| Access token + rate limit | Only invited people can use it | In progress | Rules |
| Sound effects | Free-licence sounds by rules | Planned | Rules |
| Voice-over | Record your voice; music dips under it | Planned | Video engine |
| Logo to video, photos to video | Short clips from images | Planned | Video engine |
| Ideas and scripts | Content ideas and shot lists | Planned | AI model |
| Background change | Replace the background | Planned (Beta only) | not yet chosen |

[company/state/TRACKER.md; company/handoffs/H-0047-return.md; H-0048-return.md; worktree returns H-0049, H-0050]

## 5. Where AI is used, and where it is not

Our rule is: **use AI only where nothing simpler works**, and always give a human way to fix it [ADR-0029, rules R2 and R3].

- **Used: speech recognition.** Turning sound into words has no simple rule-based option. It runs on our own computer, for free. Because it makes mistakes, the caption editor lets you fix it.
- **Used later: ideas and scripts.** Writing ideas needs a language model (Claude). It is capped at $0.01 per request and $0.50 per day [company/state/STATE.md]. It is not live yet because the access key is missing.
- **Not used: cutting, timing, maths.** Code does these. An AI can be wrong about numbers. Code is not.
- **Not used: watching your video.** We never send your video to an AI service.

Today an edited Short uses **0 AI language-model tokens** [company/state/STATE.md]. That is the efficiency we want.

## 6. The technical side, explained

- **Upload (web server, FastAPI).** Receives your clip and refuses clips over 60 s or unreadable files. *Like a front desk that checks your ticket.* [H-0047-return.md]
- **Transcription (Whisper, "faster-whisper").** Listens and writes each word with its start and end time. *Like a court stenographer.*
- **Edit plan and checker (Python + a schema).** The plan is the timeline file. The checker compares it with a fixed rulebook (the schema) and blocks anything invalid. *Like a building inspector who signs off before the builders start.*
- **Renderer (FFmpeg).** The free, standard video tool that cuts, colours and joins the video. *Like the cook following the recipe.*
- **Captions with Arabic support (libass).** Draws subtitles onto the video. It joins Arabic letters correctly. We set it to choose reading direction automatically [CLAUDE.md, experiments/E6.md]. *Like a sign-writer who knows Arabic calligraphy rules.*
- **Studio app (web page in English and Arabic).** The buttons you click. Every click becomes one small, undoable change to the recipe.
- **Hosting.** Today it runs only inside our private development computer (a GitHub Codespace), on a private port [company/state/STATE.md]. It is not on the public internet.

## 7. Quality and safety

- **Automated tests.** The full test suite ran today: **559 passed, 8 skipped, 0 failed, in 75 s** [run of `pytest -q tests` on proto/studio, 2026-11-29]. The caption branch reported 592 passing [H-0049-return.md].
- **The checker.** No video is made from a recipe the checker rejects. Features the engine cannot do are refused, not silently ignored [docs/CAPABILITIES.md].
- **Consent.** Being built: no upload until the box is ticked, and the server keeps a dated record of the agreement [H-0050-return.md].
- **Access.** Being built: a secret link (token) for every request, and limits such as 5 uploads per hour [H-0050-return.md].
- **Footage rights.** Our test clips are for internal development only. Their rights are not yet verified [company/state/STATE.md].
- **Deleting footage.** The plan is a 90-day maximum and a "delete project" button [company/handoffs/STUDIO-contract.md]. The 90-day rule is still awaiting the Founder's signature (ADR-0024). Automatic deletion is **not yet proven** in the current code.

## 8. Costs and speed

All on a 2-core computer with no graphics card.

- **Cost per video (estimate):** median $0.008, slower cases $0.011, against a target of $0.01 [docs/COST_BASELINE.md]. Measured parts alone: about $0.0025 median [docs/COST_BASELINE.md].
- **Preview** (small size) of a 34–37 s clip: 8.0–8.9 s; with lighting 10.9–11.8 s. Target is 15 s or less [H-0047-return.md, H-0048-return.md].
- **Preview with word highlight:** 6.3–6.6 s for a 30 s clip [H-0049-return.md].
- **Full export** (1080×1920): 51–57 s [H-0047-return.md, H-0048-return.md].
- **Transcription** of a new 36 s clip: 142 s. This is the slowest step [H-0047-return.md].
- **Undo / redo:** instant, because previews are saved [H-0047-return.md].

## 9. What's honest to say today

**Real strengths**
- Editing is predictable and checkable: every change is a readable, undoable step.
- Running costs are close to zero; no AI tokens per edited video today.
- Arabic letter joining works in the caption engine.

**Not yet proven**
- Arabic transcription quality. It currently fails on our Arabic clips; this is the biggest blocker [company/state/STATE.md].
- That any feature works on 3 real clips in English and Arabic.
- That Arabic captions look right on screen (the frames were only checked in code, not by eye) [H-0049-return.md].
- Right reading direction for mixed-language lines (a fix was decided but not built).
- Live AI ideas and scripts (no access key yet).
- Staying under $0.01 for long or slow clips.
- Automatic deletion of footage after 90 days.
- Rights to the test footage.

**Biggest risks**
- Arabic speech recognition may stay weak; then users depend on the caption editor.
- The sprint is short, and much work is still "in progress."
- No real creators have tried it yet (0 of 5 partners recruited) [company/state/TRACKER.md].

## 10. What's next

Target dates from the sprint plan [ADR-0029]:

- **1 Dec - Core edit loop safe.** Upload, auto edit, preview, undo, export, all reliable.
- **3 Dec - Readable, correctable Arabic captions.** Merge the caption and caption-editor work; one quality review.
- **5 Dec - Create tab basics.** Logo to video, photos to video, ideas.
- **7 Dec - Pilot-ready.** Access token, consent, partner flow, better Arabic transcription. Anything weak gets a "Beta" label or is cut.
- **10 Dec - MVP freeze** and 3 real partner jobs.

## 11. Glossary

- **Short:** a vertical video, 30–60 seconds, for phones.
- **Timeline:** the text file that describes the edit; our "recipe."
- **Schema:** the rulebook that says what a valid timeline looks like.
- **Checker (validator):** code that tests the timeline against the schema.
- **Render:** turning the recipe into a real video file.
- **FFmpeg:** a free, widely used video-processing program.
- **libass:** a free program that draws subtitles, including Arabic.
- **Speech recognition (ASR):** software that turns speech into text with timings.
- **Whisper:** the open speech-recognition model we run locally.
- **Token (access):** a secret code that lets only invited people in.
- **Token (AI):** a small unit of text an AI model reads or writes; it costs money.
- **Code-switching:** mixing languages, such as Arabic and French, in one sentence.
