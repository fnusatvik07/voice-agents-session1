# Class 1 commands. Run `make` to see the list.
# Every target is a normal command you can also type yourself (shown with `make -n <target>`).

.DEFAULT_GOAL := help
PY := uv run python

help:            ## show this list
	@grep -E '^[a-z0-9-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  \033[36mmake %-12s\033[0m %s\n", $$1, $$2}'

# ---- setup ---------------------------------------------------------------------------------
setup:           ## install everything (Python packages)
	uv sync
keys:            ## check that the API keys in .env work
	$(PY) scripts/check_keys.py
lab:             ## open the notebooks in Jupyter
	uv run jupyter lab notebooks/

compare:         ## Sandwich vs Speech-to-Speech on the same customer (waiting times)
	$(PY) sandwich_agent/demos/5_compare.py

# ---- the sandwich agent, one part at a time ------------------------------------------------
listen:          ## LISTEN only: a recorded customer -> text
	$(PY) sandwich_agent/demos/1_listen.py
listen-mic:      ## LISTEN only: YOUR voice -> text
	$(PY) sandwich_agent/demos/1_listen.py --mic
think:           ## THINK only: type as the customer, watch tools + reply
	$(PY) sandwich_agent/demos/2_think.py
speak:           ## SPEAK only: text -> audio (plays it). Optional: make speak TEXT="..."
	$(PY) sandwich_agent/demos/3_speak.py $(TEXT)
agent:           ## the whole agent on 3 recorded turns (plays replies)
	$(PY) sandwich_agent/demos/4_full_agent.py
agent-mic:       ## talk to the whole agent in the terminal (headphones!)
	$(PY) sandwich_agent/demos/4_full_agent.py --mic

# ---- servers (open http://localhost:8000) --------------------------------------------------
app:             ## the project's own server + web page
	cd sandwich_agent && uv run python main.py
studio:          ## Agent Studio: watch every step live (open http://localhost:8010)
	uv run uvicorn server:app --app-dir agent_studio --port 8010
s2s:             ## speech-to-speech version (gpt-realtime) on 3 recorded turns
	$(PY) -m voice_agent.s2s

# ---- course material -----------------------------------------------------------------------
notebooks:       ## rebuild and re-run all notebooks
	$(PY) scripts/build_notebooks.py --execute
videos:          ## re-render all class videos
	for f in scripts/videos/make_*.py; do $(PY) $$f || exit 1; done
	$(MAKE) small-videos
small-videos:    ## make the light copies the notebooks embed (WebM + MP4 back-up)
	mkdir -p assets/videos/small
	for f in assets/videos/v*.mp4; do n=assets/videos/small/$$(basename $$f .mp4); \
	  ffmpeg -loglevel error -y -i $$f -vf scale=640:-2 -c:v libvpx-vp9 -crf 42 -b:v 0 -row-mt 1 -deadline good -cpu-used 4 -c:a libopus -b:a 40k -ac 1 $$n.webm || exit 1; \
	  ffmpeg -loglevel error -y -i $$f -vf scale=640:-2 -c:v libx264 -crf 32 -preset slow -pix_fmt yuv420p -c:a aac -b:a 48k -ac 1 -movflags +faststart $$n.mp4 || exit 1; done

.PHONY: compare studio help setup keys lab listen listen-mic think speak agent agent-mic app s2s notebooks videos small-videos
