# Defect Reports: `soundBot.py`

## Defect Summary Table

| Defect ID | Severity | Phase Found | Summary | Status | Verification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **DEF-01** | Critical | Step 2 / Static Inspection | Hardcoded plaintext Discord bot tokens committed in source code. | **Resolved** | Rotated tokens; loaded via `.env` / `os.getenv()` (PR #1). |
| **DEF-02** | High | Step 3 / Static & Black-Box | 29 mixed-case dictionary keys in `soundboard_mapping` were unreachable due to `.lower()` lookup. | **Resolved** | Lowercased all keys; verified by `test_bb02` (PR #2 & #3). |
| **DEF-03** | High | Step 3 / Static Inspection | Malformed audio file paths (stray backticks, spaces, typo `soundboarseds/`, empty `.mp3`) caused runtime playback failures. | **Resolved** | Repaired paths and removed blank entries (PR #2). |
| **DEF-04** | Medium | Step 3 / Ruff Static Analysis | 15 duplicate dictionary keys (`F601`) silently overwrote earlier audio mappings. | **Resolved** | Deduplicated keys; verified `ruff check soundBot.py` passes with 0 errors (PR #2). |
| **DEF-05** | Medium | Step 3 & 5 / Static & White-Box | Blind `except Exception:` blocks, unused `global voice_ready`, and silent user failure when FFmpeg errored. | **Resolved** | Narrowed exceptions; added channel error notification; verified by `test_wb06` (PR #2 & #4). |

---

## Detailed Defect Reports

### DEF-01: Hardcoded Plaintext Discord Bot Tokens in Source Code
- **Severity / Priority:** Critical / P0
- **Environment:** Python 3.14, `discord.py` 2.7.1, initial repository baseline
- **Steps to Reproduce:** Inspect `bot.run(...)` and commented token strings in `soundBot.py` at baseline commit.
- **Expected Result:** Secrets are loaded from environment variables (`.env`) and never committed to Git.
- **Actual Result:** Live and historical Discord bot tokens were exposed in plaintext.
- **Resolution & Verification:** Rotated tokens in Discord Developer Portal, replaced with `os.getenv("BOT_TOKEN")`, and added `.env` to `.gitignore` alongside `.env.example` (PR #1).

### DEF-02: Unreachable Mixed-Case Trigger Keys in `soundboard_mapping`
- **Severity / Priority:** High / P1
- **Environment:** Python 3.14, `soundBot.py`
- **Steps to Reproduce:** Send a Discord message containing `"Jean rasczak"` or `"JEAN RASCZAK"` while connected to the voice channel.
- **Expected Result:** Bot normalizes input to lowercase, matches `soundboard_mapping`, and plays the audio clip.
- **Actual Result:** Because `on_message()` evaluates `message.content.lower() in soundboard_mapping`, any dictionary key containing uppercase characters (29 total keys) was unreachable and silently ignored.
- **Resolution & Verification:** Converted all 29 mixed-case keys to lowercase (PR #2) and verified via automated black-box test `test_bb02_valid_uppercase_trigger_normalizes_and_plays` (PR #3).

### DEF-03: Malformed and Blank Audio File Paths in `soundboard_mapping`
- **Severity / Priority:** High / P1
- **Environment:** Python 3.14, `soundBot.py`
- **Steps to Reproduce:** Trigger keys `i know`, `price1`, `huntercounter`, `huntercounter 1`, `db4`, or `db 4`.
- **Expected Result:** Each trigger points to a valid audio file path under `soundboards/`.
- **Actual Result:** Paths contained stray backticks (`"s`oundboards/ajerkmp3.MP3"`, `"sound`boards/codMuppet.mp3"`), embedded spaces (`"dbusefu    l.mp3"`), misspelled directories (`soundboarseds/`), and empty filenames (`"soundboards/.mp3"`).
- **Resolution & Verification:** Corrected the four corrupted path strings and removed the two empty `.mp3` placeholder keys (PR #2).

### DEF-04: Duplicate Dictionary Keys in `soundboard_mapping` (Ruff `F601`)
- **Severity / Priority:** Medium / P2
- **Environment:** Python 3.14, `ruff` v0.17.7
- **Steps to Reproduce:** Run `ruff check soundBot.py` on the baseline file.
- **Expected Result:** Every trigger key in `soundboard_mapping` is unique.
- **Actual Result:** 15 duplicate keys were flagged (`gimli`, `bsb`, `lost`, `faaaa`, etc.), causing later entries to silently overwrite earlier ones.
- **Resolution & Verification:** Deduplicated all 15 repeated keys via `ruff --fix` and manual review; verified `ruff check soundBot.py` returns `All checks passed!` (PR #2).

### DEF-05: Blind Exception Handling & Silent Playback Failure in `on_message()`
- **Severity / Priority:** Medium / P2
- **Environment:** Python 3.14, `discord.py` 2.7.1
- **Steps to Reproduce:** Trigger a valid sound when `FFmpegPCMAudio` raises an `OSError` or `discord.ClientException`.
- **Expected Result:** The bot catches the playback error cleanly and notifies the user in the Discord channel.
- **Actual Result:** The bot caught blind `Exception`, printed to stdout only, and left the user with no feedback in Discord.
- **Resolution & Verification:** Narrowed exception handler to `(discord.ClientException, OSError)`, added `await message.channel.send("Error playing that sound file.")`, and verified with automated white-box test `test_wb06_on_message_ffmpeg_error_caught_and_notifies_user` (PR #2 & #4).