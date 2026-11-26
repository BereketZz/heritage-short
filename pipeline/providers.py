"""Provider adapter contract. Keep credentials in environment variables.

Implement these adapters for providers you actually use. Each adapter should
call log_call(stage, model, parameters, seed, started, cost_usd, status).
This starter intentionally performs no remote calls and embeds no API key.
"""
from .__main__ import log_call

def generate_keyframe(*, prompt: str, reference: str|None, seed: int, output: str):
    raise NotImplementedError('Configure an image provider and log its call with log_call().')

def generate_video(*, image: str, motion_prompt: str, seed: int, output: str):
    raise NotImplementedError('Configure a video provider and log its call with log_call().')

def generate_music(*, prompt: str, seed: int, output: str):
    raise NotImplementedError('Configure a music provider and log its call with log_call().')

def generate_narration(*, text: str, language: str, output: str):
    raise NotImplementedError('Configure a TTS provider and log its call with log_call().')
