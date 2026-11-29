.PHONY: studio studio-token test

PY ?= .venv/bin/python

# H-0047: Studio on http://localhost:8000 (one worker; jobs run in a background thread)
studio:
	$(PY) -m uvicorn --factory app.server:create_app --host 0.0.0.0 --port 8000

# H-0050: print the sign-in link again (the token is STUDIO_TOKEN, else studio_data/token, made on first start)
studio-token:
	@$(PY) -c "from app.auth import load_token; from app.server import data_root; \
	print('http://localhost:8000/?t=' + load_token(data_root())[0])"

test:
	$(PY) -m pytest -q
	$(PY) -m ruff check .
