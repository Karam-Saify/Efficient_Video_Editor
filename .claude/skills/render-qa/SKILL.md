---
name: render-qa
description: Visual caption check on a rendered video. Extracts 3 frames per clip and judges connected Arabic letters, right-to-left order, mixed English words, outline readability and safe zones, with pass/fail per frame (ADR-0029 addendum item 3). Use after any caption or render change.
---
Input: one or more rendered MP4s (preview or export) plus the timeline.json that made each one.

1. **Pick 3 frames per clip** where a caption is on screen: the first caption, the caption with the most Arabic+Latin mixing, and one inside a zoom or animation. Take the times from `tracks.captions` in the timeline, at the middle of each caption.
2. **Extract:** `ffmpeg -v error -ss <sec> -i <video> -frames:v 1 out/qa/<YYYY-MM-DD>/<clip>_<n>.png` (the `out/` folder is git-ignored; never commit frames).
3. **Look at each PNG** with the Read tool. Judge 5 checks, each pass/fail with a ≤10-word reason:
   - `connected`: Arabic letters are joined (no isolated forms inside words)
   - `rtl`: Arabic words read right to left; the line starts at the right
   - `mixed`: English/Latin words sit in the right place and are not reversed
   - `readable`: outline/box makes the text legible on this background
   - `safe_zone`: text is inside the 9:16 safe zone and does not cover burned-in text or the face
4. **Record** `out/qa/<date>/render_qa.json`: `[{clip, frame, t_ms, text, connected, rtl, mixed, readable, safe_zone, note}]`, plus one summary line per clip.
5. **Verdict:** a clip passes only if all 15 checks pass. Any fail becomes a tracker row titled `[RENDER] …` or `[LANGUAGE] …` (METRICS.md measurement rules).
Report honestly: say which frames you actually viewed. Never claim a pass for a frame you did not open.
