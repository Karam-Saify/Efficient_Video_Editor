# Efficient_Video_Editor
## Studio (H-0047)
```
.venv/bin/pip install -r requirements.txt   # adds fastapi, uvicorn, python-multipart
make studio                                 # http://localhost:8000 (Codespace: open the forwarded port 8000)
```
Upload a clip (≤ 60 s, ≤ 200 MB), pick the spoken language, then Auto edit · Captions · Auto zoom · Remix · Undo/Redo · Export.
Projects live in `studio_data/` and renders in `cache/<video_id>/studio/` (both git-ignored).
