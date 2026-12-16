# Test Plan: Discord Soundboard Bot (`soundBot.py`)

## 1. Test Objectives
- Verify that `soundBot.py` reliably connects to a configured Discord voice channel on startup and handles connection failures gracefully.
- Validate that text triggers accurately map to valid audio file paths and enforce all voice-state preconditions before playback.
- Identify static code defects, unreachable trigger keys, malformed file paths, and unhandled runtime exceptions through static analysis and automated dynamic testing.
- Establish a repeatable `pytest` regression suite with branch and statement coverage reporting.

## 2. Scope
### In Scope
- `on_ready()` voice channel lookup and exponential backoff retry loop.
- `on_message()` event filtering, phrase lookup, voice-channel validation, and `FFmpegPCMAudio` playback invocation.
- `soundboard_mapping` dictionary integrity (key normalization, duplicate keys, file path syntax).
- Secret management and module import safety (`BOT_TOKEN` environment loading).

### Out of Scope
- Discord API server-side gateway infrastructure and voice packet transport internals.
- Audio codec transcoding internals within the external FFmpeg binary.
- Full-library audio copyright/content verification across all 2,483 mapped clips (testing uses representative fixture paths).

## 3. Test Environment & Tools
- **OS / Runtime:** Windows 11, Python 3.14.3 (`.venv` virtual environment)
- **Frameworks & Libraries:** `pytest` 9.2.0, `pytest-asyncio` 1.5.0, `pytest-cov` 7.1.0, `unittest.mock`
- **Static Analysis:** `ruff` 0.17.7 + manual line-by-line code inspection
- **Version Control:** Git + GitHub (`MrOliverW/discord-soundbot-qa`) with feature-branch Pull Requests

## 4. Test Approach
1. **Static Testing:** Run `ruff check soundBot.py` and perform a structured manual code review of `soundBot.py` (including an automated AST/dictionary audit of `soundboard_mapping`) to catch syntax anomalies, unreachable keys, duplicate keys, and security/reliability issues prior to execution.
2. **Black-Box Testing:** Design test cases using **Equivalence Partitioning** (message input classes) and **Decision Table Testing** (combinations of user voice state, bot readiness, channel match, and playback status) without inspecting internal implementation branches.
3. **White-Box Testing:** Build isolated `pytest-asyncio` unit tests using `AsyncMock` and `MagicMock` to exercise every statement, conditional branch, exception handler, and `while` retry loop in `on_ready` and `on_message`, measuring results via `pytest --cov=soundBot --cov-branch`.
4. **Defect Management & Regression:** Log discovered issues in formal defect reports, implement fixes on dedicated branches, verify fixes via targeted confirmation tests, and re-run the full suite.

## 5. Risks & Mitigations
| Risk | Impact | Mitigation |
| :--- | :--- | :--- |
| Live Discord gateway calls during unit tests cause network hangs or rate limits | High | Isolate `bot.run()` behind `if __name__ == "__main__":` and mock `bot.fetch_channel`, `Message`, and `VoiceClient` in `pytest`. |
| Missing local `.mp3`/`.ogg` files or FFmpeg binary on CI/grader machines | Medium | Mock `discord.FFmpegPCMAudio` in unit tests and include two small sample `.mp3` files in `soundboards/` for live demo verification. |
| Large 2,483-entry dictionary hides typos and duplicate keys during manual reading | Medium | Combine manual inspection of logic functions with targeted static checks on `soundboard_mapping`. |

## 6. Entry & Exit Criteria
### Entry Criteria
- Source code (`soundBot.py`) is hosted in a public GitHub repository with hardcoded tokens removed and rotated.
- Virtual environment installs cleanly from `requirements.txt` and `import soundBot` executes without side effects.

### Exit Criteria
- Test Plan, Static Testing report, Black-Box test suite (6+ cases), White-Box automated test suite (4+ cases), Coverage report, 2+ Defect Reports (with fixes and retests), AI-Assisted Testing log, and Presentation slides are committed and merged to `main`.
- All automated tests pass (`0` failures) with statement and branch coverage documented.

## 7. Test Deliverables
- `README.md` & `docs/TEST_PLAN.md`
- `docs/STATIC_TESTING.md` (manual review + `ruff` output + remediation evidence)
- `docs/BLACK_BOX_TESTING.md` & `tests/test_black_box.py`
- `docs/WHITE_BOX_TESTING.md`, `tests/test_white_box.py`, and `docs/coverage_report.txt`
- `docs/DEFECT_REPORTS.md`
- `docs/AI_ASSISTED_TESTING.md`
- Presentation slides & demo recording