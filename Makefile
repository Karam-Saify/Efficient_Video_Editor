.PHONY: studio test

PY ?= .venv/bin/python

# H-0047: Studio on http://localhost:8000 (one worker; jobs run in a background thread)
studio:
	$(PY) -m uvicorn --factory app.server:create_app --host 0.0.0.0 --port 8000

test:
	$(PY) -m pytest -q
	$(PY) -m ruff check .
