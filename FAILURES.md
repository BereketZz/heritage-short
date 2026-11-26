# Failure journal

No provider or GPU calls have been made. During local production, the environment inspection found no `ffmpeg`/`ffprobe` executable and the installed Windows speech voices are English only. That blocks rendering MP4 and producing a suitable Amharic voice track locally. The working fallback is a browser-based illustrated animatic, Amharic voiceover script, English SRT subtitles, and an original 68-second instrumental score generated locally. To finish the deliverable, add a genuine Amharic narration recording/provider and a video renderer, then assemble and inspect both aspect ratios.

| Date | Stage / failure | Attempts | Resolution / evidence |
|---|---|---|---|
| 2026-11-25 | Assembly and narration: FFmpeg unavailable; system TTS has no Amharic voice | Checked available executables and installed system speech voices | Created the local HTML animatic and kept narration as reviewed Amharic text rather than substituting an English voice; MP4 remains blocked |
| | | | |
