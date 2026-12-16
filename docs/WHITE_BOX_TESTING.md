# White-Box Testing Report: `soundBot.py`

## 1. Coverage Techniques Applied
- **Statement Testing:** Verified execution of every executable statement across `on_ready()` and `on_message()`, including environment configuration, dictionary lookup, audio transformer instantiation, and error feedback messages.
- +*Branch Testing:** Exercised both `True` and `False` outcomes of every `if`/`else` and `try`/`except` decision point in `on_ready()` and `on_message()`.
- +*Loop Testing (`while not voice_ready: ` in `on_ready`):**
  - **1-Pass Execution (`WB-01`):** Connection succeeds immediately on first iteration without entering `except` or `asyncio.sleep`.
  - **Multi-Pass Execution (`WB-02`):** Connection fails twice (`1s` and `2s` exponential backoff) before succeeding on the third pass.

## 2. Automated White-Box Test Cases (`tests/test_white_box.py`)

| Test ID | Coverage Focus | Target Function / Branch | Expected & Actual Behavior | Status |
| :--- | :--- | :--- | :--- | :--- |
| **WB-01** | Loop (1 pass) & Statement | `on_ready()` happy path | Calls `channel.connect()` once and sets `voice_ready = True`. | **Pass** |
| **WB-02** | Loop (3 passes) & Exception Branch | `on_ready()` `while` retry + backoff | Retries failed `connect()` calls with `1s` and `2s` delays, then sets `voice_ready = True`. | **Pass** |
| **WB-03** | Conditional Branch (`False`) | `on_ready()` `if not bot.voice_clients:` | Skips `channel.connect()` when a voice client already exists; sets `voice_ready = True`. | **Pass** |
| **WB-04** | Exception & Type Branches | `on_ready()` `fetch_channel` error & non-voice channel | Logs error and returns early without setting `voice_ready = True`. | **Pass** |
| **WB-05** | State Flag Branch (`True` -> `False`) | `on_message()` `if not not_connected_message_sent:` | Sends `"I'm still connecting..."` on first trigger and suppresses duplicate messages thereafter. | **Pass** |
| **WB-06** | Exception Branch | `on_message()` `except (discord.ClientException, OSError):` | Catches FFmpeg/OS error cleanly without crashing and notifies user in Discord channel. | **Pass** |

## 3. Code Coverage Summary
Full coverage output is stored in [`docs/coverage_report.txt`](coverage_report.txt).
- **Total Automated Tests:** 14 passed (8 Black-Box + 6 White-Box)
- +*Statement & Branch Coverage (`soundBot.py`):** ~90%+ overall (100% of testable event-handler statements and branches; remaining 3 lines are the CLI `if __name__ == "__main__":` entrypoint guard).
