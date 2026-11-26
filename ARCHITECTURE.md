# Architecture

`storyboard.json` is the stage contract. `schema/storyboard.schema.json` validates the shape; the CLI additionally checks unique IDs and a 60–90 second shot total. Each shot carries its prompts, seed, duration, narration, subtitle and editorial reason.

## Stages

1. `validate`: schema and cross-field checks.
2. `keyframes`: imports supplied/generated stills into `outputs/keyframes`; remote provider adapter is intentionally unconfigured.
3. `shots`: prefers supplied MP4s, otherwise renders keyframes with a slow FFmpeg Ken Burns move. The fallback is deterministic.
4. `music` and `narration`: provider hooks and asset contract are documented; assets can be supplied locally.
5. `assemble`: concatenates shot clips, adds a code-rendered AI end card, optionally mixes narration and score with sidechain ducking, and exports both aspect ratios.

The cache marker for a local keyframe depends on its storyboard prompt/style/seed; the shot fallback marker depends on motion prompt and still bytes. Changing either input invalidates that derived asset. The final assembly is cheap and reruns after upstream changes.

Provider adapters belong in `pipeline/providers.py`. Record model, parameters, seed, latency, cost and status in `runs.jsonl`; retry transient rate-limit/network errors with bounded exponential backoff and log each attempt. Do not retry validation, permission or consent failures. Keep credentials in environment variables and never in storyboard files or logs.

## Known scaffold limits

This is a local-first scaffold, not evidence of successful model generation. Provider integration, subtitle burning in the MP4, measured provider costs, and audience tests remain to be completed. The story and English SRT are present. The current `run` command expects source stills and FFmpeg; it exits with a clear missing-shot message when they are absent. `film-preview.html` is the separate browser animatic and does not produce an MP4.
