---
name: moneyprinterturbo-setup
description: "User's MoneyPrinterTurbo install (portable Windows bundle at C:\\MPT, v1.3.10), its Python, and config choices"
metadata:
  node_type: memory
  type: reference
  originSessionId: 38eade8c-661e-4c74-8a23-38e66c5878d6
  modified: 2026-11-11T00:29:39.004Z
---

- Portable bundle: launchers `C:\MPT\start.bat` / `api.bat`; source in `C:\MPT\MoneyPrinterTurbo`; bundled interpreter `C:\MPT\lib\python\python.exe` (system `python` lacks its deps; no .venv, no uv). Version v1.3.10 as of 2026-11-10.
- config.toml: video_source = "pixabay" (user's Pixabay key is set — never print it), tts_server "azure-tts-v1" (Edge voices), voice_name "es-DO-EmilioNeural-Male", llm_provider "claude_code", font MicrosoftYaHeiBold.ttc.
- Verified in local code: passing `video_script` + `video_terms` skips the LLM; pause tags like `[pausa: 0.4s]`; no custom on-screen overlays beyond subtitles; `custom_audio_file` supports the user's own voice instead of TTS.
- Batch: `cli.py --batch-file <json>` (array of VideoParams objects). Supernova Shorts manifest: `C:\YT_agent_skill\mpt\shorts_supernovas.json`.

Related: [[windows-python-command]]
