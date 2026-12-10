# Timeline v0 capabilities

Generated from `src/capabilities.py` by `python -m src.capabilities --write`; `tests/unit/test_capabilities.py` fails if this file drifts. Do not edit by hand.

A field with kind `render` and rendered `n` is rejected by `src.validate` with `UNSUPPORTED_FIELD` and its JSON path, so a timeline never carries an instruction the renderer silently ignores. `meta` fields are checked but are not render instructions.

| field | kind | validated | rendered | notes |
|---|---|---|---|---|
| `version` | meta | y | n | const "0.1"; document version, not a render input |
| `canvas.width` | render | y | y | output width (scale/crop target) |
| `canvas.height` | render | y | y | output height |
| `canvas.fps` | render | y | y | output frame rate; also the one-frame tolerance of E_DURATION |
| `target_duration_ms` | meta | y | n | checked against the sum of clip lengths (E_DURATION) |
| `sources[].id` | render | y | y | key that clips reference (E_DUPLICATE_ID, E_SOURCE_MISSING) |
| `sources[].path` | render | y | y | ffmpeg input; repo-relative, protected roots refused (E_SOURCE_PATH, E_SOURCE_MISSING) |
| `sources[].duration_ms` | meta | y | n | bounds clip out_ms (E_RANGE) |
| `sources[].sha256` | meta | y | n | integrity check when given (E_SOURCE_HASH) |
| `sources[].has_audio` | render | y | y | false: that source's clips get silence (anullsrc) |
| `tracks.video[].id` | meta | y | n | unique id (E_DUPLICATE_ID); effect target key |
| `tracks.video[].source` | render | y | y | which input the clip trims |
| `tracks.video[].in_ms` | render | y | y | trim start, source time (E_RANGE) |
| `tracks.video[].out_ms` | render | y | y | trim end, source time (E_RANGE, E_OVERLAP) |
| `tracks.video[].crop` = `"center"` | render | y | y | centre crop to the canvas |
| `tracks.video[].crop` = `"auto_face"` | render | y | n | no face tracking yet: UNSUPPORTED_FIELD |
| `tracks.captions[].id` | meta | y | n | unique id (E_DUPLICATE_ID) |
| `tracks.captions[].text` | render | y | y | burned in via libass; EXP-008 font pair (Noto Sans Arabic + Noto Sans, `\fn` run tags); a character outside both fonts' ranges fails the render |
| `tracks.captions[].start_ms` | render | y | y | output time (E_CAPTION_BOUNDS) |
| `tracks.captions[].end_ms` | render | y | y | output time (E_CAPTION_BOUNDS) |
| `tracks.captions[].style` | render | y | y | preset from src/presets.py: clean (default), bold_box, hook; one ASS style each, EXP-008 pair, Regular weight, Encoding -1; any other name: UNSUPPORTED_FIELD |
| `tracks.captions[].dir` | render | y | y | base direction; code sets the majority script (ADR-0027 item 6); the renderer forces it with an LRM/RLM mark when the first strong character disagrees (H-0058) |
| `tracks.captions[].human_verified` | meta | y | n | H-0050: a person checked or edited the caption (Studio caption editor, op edit_caption); not drawn |
| `tracks.effects[].type` | render | y | y | zoom = punch-in on the output: centre crop by 1/scale, scaled back to the canvas, instant in/out, under the captions (overlay with `enable`) |
| `tracks.effects[].target` | meta | y | n | must be a clip id (E_EFFECT_TARGET); the clip that contains at_ms, bookkeeping only (the zoom applies to output time) |
| `tracks.effects[].at_ms` | render | y | y | output time, zoom start (E_EFFECT_BOUNDS) |
| `tracks.effects[].duration_ms` | render | y | y | zoom length; window must end by the timeline end (E_EFFECT_BOUNDS) |
| `tracks.effects[].scale` | render | y | y | 1.0 to 2.0, default 1.2 (src/presets.py); outside: UNSUPPORTED_FIELD (no zoom-out) |
| `tracks.audio[].source` | render | y | n | extra audio tracks are not mixed: UNSUPPORTED_FIELD |
| `tracks.audio[].gain_db` | render | y | n | not rendered |
| `tracks.audio[].duck_under_speech` | render | y | n | not rendered |
| `look.preset` | meta | y | n | auto/brighter/warm/cool: which rule chose the values (src/look.py) |
| `look.strength` | meta | y | n | 0-100; already folded into the eq values |
| `look.eq.brightness` | render | y | y | FFmpeg eq brightness, -0.2 to 0.2, on the concatenated output |
| `look.eq.contrast` | render | y | y | FFmpeg eq contrast, 0.8 to 1.4 |
| `look.eq.saturation` | render | y | y | FFmpeg eq saturation, 0.8 to 1.4 |
| `look.eq.gamma` | render | y | y | FFmpeg eq gamma, 0.8 to 1.5 |
| `look.temperature_k` | render | y | y | lutyuv chroma shift after eq, 250 K/level; 6500 neutral |
| `look.denoise` | render | y | y | light hqdn3d before eq |
| `look.measured.mean_luma` | meta | y | n | source mean luma the values came from |
| `look.measured.contrast` | meta | y | n | source luma standard deviation the values came from |
| `tracks.captions[].words[].text` | render | y | y | one word of the karaoke timing (E_CAPTION_WORDS); joined by spaces = the caption text; ignored by the other animations |
| `tracks.captions[].words[].start_ms` | render | y | y | output time the word's highlight starts |
| `tracks.captions[].words[].end_ms` | render | y | y | output time the word ends (inside the caption) |
| `caption_animation.type` | render | y | y | none / pop / karaoke / fade / slide_up: ASS override tags per event (src/render/animate.py), same libass path for preview and export |
| `caption_layout.position` | render | y | y | top / middle / bottom: overrides every preset's ASS alignment and margin |
| `caption_layout.contrast.band_luma` | meta | y | n | mean luma under the caption band the colours came from |
| `caption_layout.contrast.text` | render | y | y | auto-contrast text colour for outline presets |
| `caption_layout.contrast.outline` | render | y | y | auto-contrast outline/shadow colour |
| `caption_layout.contrast.highlight` | render | y | y | karaoke highlight colour on this background |
| `caption_layout.auto` | meta | y | n | true: picked by code from burned-in text density |
| `caption_layout.text_density.top` | meta | y | n | static-edge density Auto measured in the top band |
| `caption_layout.text_density.middle` | meta | y | n | same, middle band |
| `caption_layout.text_density.bottom` | meta | y | n | same, bottom band |
| `provenance.selection` | meta | y | n | free text; type-checked only |
| `provenance.prompt_versions` | meta | y | n | object; type-checked only |
| `provenance.model_ids` | meta | y | n | object; type-checked only |
| `provenance.recipe.id` | meta | y | n | recipe id the timeline was compiled from (H-0029, ADR-0014 Proposed) |
| `provenance.recipe.version` | meta | y | n | recipe version (integer) |
| `provenance.recipe.params` | meta | y | n | the full fill: every param value used, defaults included |
| `provenance.recipe.principles` | meta | y | n | principle ids the recipe cites (ADR-0009 explanations) |
| `provenance.recipe.unrendered` | meta | y | n | recipe fields that compiled to nothing (UNRENDERED) |

## Recipe features (H-0029)

A recipe that asks for an unrendered feature still compiles, and the compile result lists the recipe field as `UNRENDERED` (`src/recipe`, `docs/RECIPE_LANGUAGE.md`).

| feature | recipe field | timeline field | rendered | notes |
|---|---|---|---|---|
| music_bed | `sound.music_bed` | `tracks.audio[].source` | n | extra audio is not mixed; no rights-cleared track |
| sfx | `sound.sfx` | `tracks.audio[].source` | n | same as music_bed |
| text_overlay | `overlays` | none | n | unspoken on-screen text; captions only show ASR words |
| per_beat_caption_style | `captions.per_beat` | none | n | set_caption_style is global (one preset) |
| reorder | `structure.reorder` | none | n | no reorder/splice op; trim keeps one window |
| transitions | `needs[]=transitions` | none | n | no transition renderer |
| b_roll | `needs[]=b_roll` | none | n | single-source timelines only |
| stickers | `needs[]=stickers` | none | n | no sticker renderer |
| speed_ramp | `needs[]=speed_ramp` | none | n | no speed op |
| zoom_ease | `needs[]=zoom_ease` | none | n | zoom is instant in/out |
| beat_sync | `needs[]=beat_sync` | none | n | no beat detection |
| keyword_highlight | `needs[]=keyword_highlight` | none | n | no caption emphasis |
| per_script_size | `needs[]=per_script_size` | none | n | EXP-008 O1 size fix not landed (Sev-2) |
| second_source | `needs[]=second_source` | none | n | one source per recipe |
| image_source | `needs[]=image_source` | none | n | timeline v0 sources are video files; no still-image input path in the renderer |
| pan_zoom | `needs[]=pan_zoom` | none | n | no animated pan/zoom (Ken Burns); zoom is a static punch-in |
