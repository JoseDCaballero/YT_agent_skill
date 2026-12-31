---
name: windows-python-command
description: "On this Windows PC, `python3` is a Microsoft Store stub; use `python` (3.11.5) to run scripts like the yt-* skill tools"
metadata:
  node_type: memory
  type: reference
  originSessionId: 38eade8c-661e-4c74-8a23-38e66c5878d6
  modified: 2026-11-10T23:46:51.520Z
---

`python3` resolves to the WindowsApps Store alias and fails ("no se encontró Python"). The real interpreter is `python` (Python 3.11.5, at AppData/Local/Programs/Python/Python311). `py` launcher also exists.

yt-dlp 2026.10.26 installed 2026-11-10 via `pip --user`; its exe dir is NOT on PATH, so call it as `python -m yt_dlp`.

**How to apply:** when a skill (e.g. the yt-* skills installed 2026-11-10 in ~/.claude/skills, see [[yt-skills-installed]]) says `python3 script.py`, run `python script.py` instead.
