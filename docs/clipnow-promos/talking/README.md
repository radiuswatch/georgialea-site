# Talking ads (Hedra Kling Avatar v2)

1. Voice: Higgsfield seed_audio, creator's preset voice. Tighten pauses + 1.08x: see the ffmpeg line in PLAYBOOK.
2. `poll.sh`: waits for the Hedra jobs (`<name>.job`) and downloads `<name>-raw.mp4` (key injected by the proxy).
   Output follows the start image's shape; a square photo gives a square video.
3. `align.py`: times captions from the known script and the voice's pauses (no Whisper model needed).
4. `build.py`: square video framed in 9:16 over a blurred fill, captions, #ad/AI badges, disclaimer, end card,
   about 2.3 Mbps so files stay under 10 MB.
