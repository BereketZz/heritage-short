# Bereket Zewde: Choosing Meaningful Work

This project documents Bereket Zewde's career change: after graduating in software engineering, he worked for a year as a customer service officer at Coop Bank before leaving to pursue freelance software development. The story and narration script are in `SCRIPT.md` and `storyboard.json`.

## Current deliverables

- CapCut export: [`outputs/Bereket Zewde - My Choice/Bereket Zewde - My Choice.mp4`](outputs/Bereket%20Zewde%20-%20My%20Choice/Bereket%20Zewde%20-%20My%20Choice.mp4)
- English subtitle file: [`assets/subtitles/en.srt`](assets/subtitles/en.srt)
- Amharic caption file: [`assets/subtitles/am.srt`](assets/subtitles/am.srt)
- Preview animatic: [`film-preview.html`](film-preview.html)

The MP4 is the current CapCut edit. It has English subtitles and music, but does not yet contain the Amharic narration. AddisAssistant rendered a separate Amharic voice-over, but that MP3 has not been added to this repository. The preview animatic is a separate storyboard preview, not the CapCut export. The visuals are symbolic illustrations, not a likeness of Bereket.

## Preview the animatic

Open `film-preview.html` in a browser. It plays eight illustrated keyframes with English subtitle cards and an original 68-second instrumental score. The vector illustrations can be regenerated with `node work/create_keyframes.mjs`; the score can be regenerated with `node work/make_score.mjs`.

## Run

Requirements: Python 3.10+ and FFmpeg/ffprobe on `PATH`.

```powershell
python -m pipeline run
```

The starter renders a slideshow-style cut from local assets and uses a slow Ken Burns motion fallback. Add generated stills as `assets/keyframes/<shot-id>.png`, narration as `assets/narration/<shot-id>.wav` (or a full narration track at `assets/narration/full.wav`), and music at `assets/music/score.wav`. The pipeline also accepts a generated shot at `assets/shots/<shot-id>.mp4`. Without narration/music assets it creates a valid silent picture edit and reports the missing assets; it does not fabricate voice or score.

Each stage is a CLI command (`validate`, `keyframes`, `shots`, `music`, `narration`, `assemble`). Generation providers are intentionally adapters: configure a provider in `pipeline/providers.py` for the services you actually have access to. Every provider invocation must use `log_call()` so `runs.jsonl` records model, parameters, seed, latency and cost. Never commit API keys; use environment variables.

```powershell
python -m pipeline validate
python -m pipeline assemble --aspect 9:16
python -m pipeline assemble --aspect 16:9
```

The local pipeline can render `outputs/film_9x16.mp4` and `outputs/film_16x9.mp4` when FFmpeg is installed. The included vector art is original programmatic illustration, not output from an image model. See `COSTS.md`, `ETHICS.md`, `DESIGN.md` and the other project notes for pipeline details and limitations.
