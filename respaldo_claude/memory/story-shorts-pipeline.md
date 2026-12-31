---
name: story-shorts-pipeline
description: "User's channel pivot (2026-11-10) to original story Shorts with per-section mood music; pipeline files and workflow"
metadata:
  node_type: memory
  type: project
  originSessionId: 38eade8c-661e-4c74-8a23-38e66c5878d6
  modified: 2026-11-11T01:21:28.345Z
---

On 2026-11-10 the user dropped the "serious" science channel idea: they want original stories/tales (fantasy/adventure, drama/emotional, humor/absurd) as Shorts (<60 s, 9:16) that keep people watching, with background music that changes to fit each part of the text.

**Why:** MoneyPrinterTurbo only supports one BGM per video, so per-section music is done as a post-process.

**How to apply:**
- Story format: `C:\YT_agent_skill\historias\*.txt` with header lines `titulo:`, `clips:` (English Pixabay terms), optional `voz:`, and `[música: <ánimo>]` tags starting each part (example: `ejemplo_dragon.txt`).
- `python tools/musica_por_partes.py preparar <historia.txt>` → `<x>.mpt.json` (no BGM) + `<x>.secciones.json`; run MPT batch (see [[moneyprinterturbo-setup]]); then `mezclar <MPT task dir> <x>.secciones.json` → `C:\YT_agent_skill\videos\<x>.mp4` (crossfades, ducking, loudnorm -14 LUFS). Tested OK 2026-11-10.
- Music library: `C:\YT_agent_skill\musica\<ánimo>\` (calma, magia, aventura, tension, epico, emotivo, alegre, comico); user downloads free tracks themselves (see musica\LEEME.txt). Was empty at setup.
- Voice profile updated at ~/.claude/youtube/voice.md. Pixabay stock includes off-topic/AI-art clips — review visuals.
