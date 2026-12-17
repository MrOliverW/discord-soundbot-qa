# Discord Soundboard Bot — Software Testing & QA Portfolio

#YouTube Walkthrough: https://youtu.be/OtIlaY4xbHQ

## Application Overview
`soundBot.py` is a Python-based Discord voice-channel soundboard bot built with `discord.py` and `FFmpeg`. When a user sends a text trigger phrase in a Discord channel, the bot validates that the user is connected to the bot's active voice channel and plays the corresponding local audio clip (`.mp3`, `.wav`, `.ogg`, `.m4a`, `.wma`).

## Technologies Used
- **Language:** Python 3.14
- **Core Libraries:** `discord.py[voice]`, `PyNaCl`, `python-dotenv`
- **External Media Engine:** FFmpeg (`discord.FFmpegPCMAudio`)
- **QA & Static Analysis Tooling:** `pytest`, `pytest-asyncio`, `pytest-cov`, `ruff`

## Features Under Test
1. **Startup & Voice Channel Connection (`on_ready`):** Fetching the target `VOICE_CHANNEL_ID` and connecting with exponential backoff retry logic.
2. **Phrase Lookup & Validation (`soundboard_mapping`):** Case-insensitive matching of incoming Discord message content against mapped audio file paths.
3. **Voice State & Playback Guardrails (`on_message`):** Ignoring bot self-messages, verifying sender voice-channel presence, checking bot readiness (`voice_ready`), enforcing same-channel membership, and preventing overlapping audio playback (`voice_client.is_playing()`).

## Quickstart & Running Tests

```bash
# 1. Create and activate virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows PowerShell

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run static analysis
ruff check soundBot.py

# 4. Run automated test suite with statement & branch coverage
pytest -v --cov=soundBot --cov-branch --cov-report=term-missing
