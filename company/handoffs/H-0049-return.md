# H-0049 return · Studio Step 3 (captions) · engineering-lead · 2026-11-29 · STATUS: PARTIAL (stopped on Operator token limit)
Branch step3/captions (not merged). Commits: 22da8b5 (Unit 0), fa82f8c, 3ae5a68, + this one (scripts/caption_qa.py + return).
Evidence: pytest 592 passed, 8 skipped (tests/, 84 s, at 3ae5a68); ruff clean.
What works:
- Unit 0: F1 NaN/Infinity -> E_SCHEMA (src/validate `_non_finite`, fixture look/invalid/li8); F3 Auto look/position measure every source, duration-weighted (app/tools.py `_stats`); F4 strength 0 = no filter (denoise False, no eq/lutyuv in graph). Tests in tests/unit/test_look.py.
- Schema first: `caption_animation.type` (none/pop/karaoke/fade/slide_up), caption `words[]` (E_CAPTION_WORDS), `caption_layout.contrast`; 6 valid + 9 invalid fixtures in tests/fixtures/timelines/animation, +1/+2 in look/; docs/CAPABILITIES.md regenerated.
- Render: src/render/animate.py. Karaoke = one event per word, same line string every event, colour tags only at word boundaries (ASS-level test for Arabic, Arabic+English, Arabizi, Arabic-French). Pop/fade/slide_up are prefix tags. All presets now have a 7-8 px outline + 3 px shadow, or a box.
- Auto contrast: src/look.py analysis v2 adds band_luma; contrast_colors() gives dark text on a white edge when band luma >= 0.62. Set by set_caption_position.
- Op set_caption_animation (undoable, note EN+AR), UI card "Animation / الحركة" with Arabic labels; tests/test_app.py.
- Wall time: Download (5) 30 s preview 540x960 with karaoke 6.53 s, Arabic karaoke 6.26 s, Arabic pop 6.62 s (scripts/caption_qa.py).
Frames I viewed: out/qa/2026-11-29/d5_karaoke_1.png, d5_karaoke_3.png (+ a zoom crop). EN karaoke highlight is readable on sky: pass.
Gaps (not done):
1. I did not open the Arabic frames (out/qa/2026-11-29/d5_ar_karaoke_{1,2,3}.png, d5_ar_pop_*.png). Connected letters and RTL are checked at ASS level only. render_qa.json is not written.
2. The Download (1) run failed because its transcript is empty (E_OP_NOTHING). A second clip with speech is needed.
3. Base direction is first strong character (libass Encoding -1), not majority script. "هيدا c'est parfait" gets RTL. Majority needs an LRM/RLM mark, which is outside the EXP-008 font pair. This needs an Operator/Creative decision.
4. No phone UI screenshots (EN/AR). There is no Playwright script in the worktree.
Reproduce: .venv/bin/python scripts/caption_qa.py "quarantine/dev/Download (5).mp4" --lines ar --animation karaoke --name d5_ar_karaoke
Top open question: majority-script base direction (gap 3). Should we accept first-strong, or allow U+200E/U+200F in fontrun?
