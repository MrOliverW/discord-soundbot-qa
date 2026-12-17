# AI-Assisted Testing Log

This document records how AI assistants (Gemini) were used across the QA lifecycle for `soundBot.py`, along with human verification, corrections, and critical evaluation.

## 1. AI Usage & Verification Log

| Phase | Prompt / Task | AI Output Summary | Human Verification & Corrections Applied |
| :--- | :--- | :--- | :--- |
| **Step 1: Test Plan** | Draft an IEEE 829-aligned test plan for `soundBot.py` | Generated scope, risks, test approach, entry/exit criteria, and repository structure. | Verified all function names, environment variables, and coverage targets against the actual `soundBot.py` source file and course rubric. |
| **Step 2: Testability Refactor** | Refactor hardcoded tokens and import-time `bot.run()` for automated testing | Replaced tokens with `os.getenv()` and guarded `bot.run()` under `if __name__ == "__main__":`. | Manually rotated exposed Discord tokens in the Discord Developer Portal, verified `.env` was git-ignored, and tested `import soundBot` in Python. |
| **Step 3: Static Analysis** | Interpret `ruff` linting output and audit `soundboard_mapping` for logic defects | Identified 22 `ruff` errors (`I001`, `F401`, `F601`, `BLE001`, `PLW0602`) plus 29 unreachable mixed-case keys and 6 malformed file paths. | Verified each path fix manually; caught 1 remaining `F601` duplicate (`'lost'`) via prefixed `ruff check` and removed it before merging. |
| **Step 4: Black-Box Tests** | Design equivalence partitions, decision table, and 8 `pytest` tests | Generated `test_black_box.py` using `AsyncMock` and `MagicMock`. | Initial AI mock setup patched `bot._connection._voice_clients`, which failed on real `discord.py` `Bot` properties. Debugged and replaced with `PropertyMock` on `type(bot).voice_clients` to achieve 8/8 passing tests. |
| **Step 5: White-Box Tests** | Generate branch and loop tests for `on_ready()` and `on_message()` | Generated 6 unit tests covering `while` retry backoff (1 and 3 passes), channel type checks, and FFmpeg error handling. | Verified 14/14 passing tests and reviewed `pytest-cov` branch report (93% statement/branch coverage) line by line. |
| **Steps 6–8: Defect Reports, AI Log & Final Docs** | Compile `DEFECT_REPORTS.md`, `AI_TESTING_LOG.md`, and update `README.md` | Drafted defect summary tables, detailed reports (`DEF-01`–`DEF-05`), and final `README.md` deliverables index. | Preserved existing `README.md` technical sections instead of overwriting; moved away from PowerShell one-liners (which escaped backticks and triggered `PSReadLine` buffer crashes) to direct VS Code editor edits before committing. |

## 2. Critical Evaluation of AI-Assisted QA
- **What Worked Well:** AI significantly accelerated boilerplate scaffolding for asynchronous `pytest-asyncio` fixtures, identifying subtle defects like unreachable mixed-case dictionary keys, and structuring IEEE 829 test documentation.
- **What Required Human Oversight:** AI-generated mocks initially misunderstood `discord.py`'s internal property bindings (`bot.voice_clients` and `bot.user`), requiring deliberate debugging and `PropertyMock` corrections. Additionally, all code edits, git branching, and repository commits were executed and verified locally by the developer.