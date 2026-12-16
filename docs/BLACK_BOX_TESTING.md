# Black-Box Testing Report: `soundBot.py`

## 1. Test Design Techniques

### Technique 1: Equivalence Partitioning (Message Input Classes)
Inputs to the chat interface are partitioned into four equivalence classes based on expected bot response:
- **EP-1 (Valid Trigger — Exact Lowercase):** Known phrase in lowercase (e.g., `"yes"`). *Expected:* Plays mapped audio clip.
- **EP-2 (Valid Trigger — Mixed/Uppercase):** Known phrase with uppercase letters (e.g., `"YES"`, `"Jean Rasczak"`). *Expected:* Normalizes to lowercase and plays mapped audio clip.
- **EP-3 (Invalid / Unmapped Phrase):** Any text not present in `soundboard_mapping` (e.g., `"hello world"`, `""`, `"yes   "` with trailing spaces). *Expected:* Ignored silently (`None`).
- **EP-4 (Self-Authored Message):** Message sent by the bot itself (`message.author == bot.user`), even if content matches a valid trigger. *Expected:* Ignored immediately to prevent self-trigger loops.

### Technique 2: Decision Table Testing (Voice State & Playback Preconditions)
When a valid trigger phrase is received from a non-bot user, behavior depends on four boolean conditions:

| Condition / Action | Rule 1 | Rule 2 | Rule 3 | Rule 4 | Rule 5 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **C1: User in a voice channel (`author.voice`)** | False | True | True | True | True |
| **C2: Bot connected & ready (`voice_clients` & `voice_ready`)** | — | False | True | True | True |
| **C3: User in same channel as bot** | — | — | False | True | True |
| **C4: Bot currently playing audio (`is_playing()`)** | — | — | — | True | False |
| **A1: Send `"You need to be in a voice channel..."`** | **X** | | | | |
| **A2: Send `"I'm still connecting to the voice channel..."`** | | **X** | | | |
| **A3: Send `"I'm not in your voice channel!"`** | | | **X** | | |
| **A4: Send `"Wait for the current sound to finish!"`** | | | | **X** | |
| **A5: Invoke `voice_client.play(source)`** | | | | | **X** |

---

## 2. Black-Box Test Cases & Execution Results

| Test ID | Technique | Input & Preconditions | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **BB-01** | EP-1 | User sends `"yes"` in same voice channel; bot ready and idle. | `voice_client.play()` invoked once; no error message sent. | `voice_client.play()` invoked once; no error sent. | **Pass** |
| **BB-02** | EP-2 | User sends `"JEAN RASCZAK"` (mixed-case trigger) in same channel; bot ready and idle. | Trigger matches normalized key and plays audio clip. | `voice_client.play()` invoked once after case normalization. | **Pass** |
| **BB-03** | EP-3 | User sends unmapped phrase `"not a real command"`. | Bot takes no action and sends no messages. | No voice playback and no channel messages sent. | **Pass** |
| **BB-04** | EP-3 (Boundary) | User sends `"yes "` (valid trigger with trailing whitespace). | Treated as unmapped key; bot takes no action. | No voice playback and no channel messages sent. | **Pass** |
| **BB-05** | EP-4 | Bot itself sends `"yes"` (`message.author == bot.user`). | Message ignored immediately; no playback or reply. | Ignored immediately (`play` and `send` not called). | **Pass** |
| **BB-06** | DT Rule 1 | User not in any voice channel (`author.voice = None`) sends `"yes"`. | Sends `"You need to be in a voice channel to use the soundboard!"`. | Sent exact prompt to channel; `play` not called. | **Pass** |
| **BB-07** | DT Rule 2 | User in voice channel sends `"yes"` while `voice_ready = False`. | Sends `"I'm still connecting to the voice channel. Please wait."`. | Sent connecting notice to channel; `play` not called. | **Pass** |
| **BB-08** | DT Rule 3 & 4 | (a) User in different voice channel; (b) User in same channel while `is_playing() == True`. | (a) Sends `"I'm not in your voice channel!"`; (b) Sends `"Wait for the current sound to finish!"`. | Both channel messages matched expected strings; `play` not called. | **Pass** |