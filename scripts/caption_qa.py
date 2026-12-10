"""H-0049 reproduction: render a caption-animation preview of a dev clip, time it, and extract QA frames.

  .venv/bin/python scripts/caption_qa.py "quarantine/dev/Download (5).mp4" --animation karaoke --name d5_karaoke
  .venv/bin/python scripts/caption_qa.py "quarantine/dev/Download (5).mp4" --lines ar --name d5_ar

Builds the timeline from the cached ingest transcript (first --seconds of the source, captions with word times),
applies set_caption_position(auto) (band + auto contrast) and set_caption_animation, validates, renders the Studio
preview (540x960 ultrafast crf 28, ADR-0006 dev-only source) and writes out/qa/<date>/<name>.{mp4,json,_<n>.png}.
`--lines ar` replaces caption texts with the fixed Arabic / mixed / Arabizi / Arabic-French test lines (the times
stay; karaoke then uses the character-length split). Frames: middle of caption 1, of the most mixed caption, and
40% into a later caption (inside the animation).
"""
from __future__ import annotations

import argparse
import datetime
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.tools import set_caption_animation, set_caption_position  # noqa: E402
from src.bidi import majority_dir, strong_counts  # noqa: E402
from src.captions import captions_from_words, words_from_transcript  # noqa: E402
from src.common import ROOT, cache_dir, probe, video_id  # noqa: E402
from src.edit.ops import EditContext  # noqa: E402
from src.render import render  # noqa: E402
from src.validate import validate  # noqa: E402

TEST_LINES = ["السعر الحقيقي هون", "شوفوا الـ Lexus الجديدة", "yalla 3al shop", "هيدا c'est parfait",
              "يا جماعة هيدا أحلى عرض", "Link in bio يا شباب", "this is تمام يا زلمة"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("--animation", default="karaoke")
    ap.add_argument("--style", default="clean")
    ap.add_argument("--lines", choices=["asr", "ar"], default="asr")
    ap.add_argument("--seconds", type=int, default=30)
    ap.add_argument("--name", required=True)
    ap.add_argument("--frame-text", action="append", default=[],
                    help="H-0058: take a frame from the first caption with exactly this text (repeatable)")
    a = ap.parse_args(argv)
    src = Path(a.source)
    tr = json.loads(next(cache_dir(video_id(src)).glob("transcript*.json")).read_text(encoding="utf-8"))
    sdur = int(float(probe(src)["duration"]) * 1000)
    dur = min(a.seconds * 1000, sdur)
    words = words_from_transcript(tr, "s1")
    clips = [{"id": "c1", "source": "s1", "in_ms": 0, "out_ms": dur}]
    caps = captions_from_words(words, clips, "s1", words_out=True)
    if a.lines == "ar":
        caps = [{**c, "text": TEST_LINES[i % len(TEST_LINES)],
                 "dir": majority_dir(TEST_LINES[i % len(TEST_LINES)])} for i, c in enumerate(caps)]
        for c in caps:
            c.pop("words")
    caps = [{**c, "style": a.style} for c in caps]
    tl = {"version": "0.1", "canvas": {"width": 1080, "height": 1920, "fps": 30}, "target_duration_ms": dur,
          "sources": [{"id": "s1", "path": src.as_posix(), "duration_ms": sdur}],
          "tracks": {"video": clips, "captions": caps}}
    ctx = EditContext(words=tuple(words), source_id="s1", base_dir=ROOT, allow_dev=True)
    tl = set_caption_position(tl, ctx, "auto")
    tl = set_caption_animation(tl, ctx, a.animation)
    if a.lines == "ar":
        for c in tl["tracks"]["captions"]:
            c.pop("words", None)
    issues = validate(tl, ROOT, allow_dev=True)
    if issues:
        raise SystemExit("\n".join(map(str, issues)))
    out = ROOT / "out" / "qa" / datetime.date.today().isoformat()
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{a.name}.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1), encoding="utf-8")
    t0 = time.monotonic()
    render(tl, out / f"{a.name}.mp4", "ultrafast", 28, allow_dev=True, size=(540, 960))
    wall = time.monotonic() - t0
    caps = tl["tracks"]["captions"]
    mixed = max(caps, key=lambda c: min(strong_counts(c["text"])))
    later = caps[len(caps) // 2]
    picks = [(caps[0], 0.5), (mixed, 0.5), (later, 0.4)]
    if a.frame_text:
        picks = [(next(c for c in caps if c["text"] == x), 0.5) for x in a.frame_text]
    frames = []
    for n, (c, f) in enumerate(picks, 1):
        t = c["start_ms"] + round((c["end_ms"] - c["start_ms"]) * f)
        png = out / f"{a.name}_{n}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t / 1000:.3f}", "-i", str(out / f"{a.name}.mp4"),
                        "-frames:v", "1", str(png)], check=True)
        frames.append({"frame": n, "t_ms": t, "text": c["text"], "png": str(png.relative_to(ROOT))})
    print(json.dumps({"name": a.name, "render_s": round(wall, 2), "timeline_s": dur / 1000,
                      "layout": tl["caption_layout"], "frames": frames}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
