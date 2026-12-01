# JARVIS — Kali Linux AI Desktop Assistant

JARVIS is a native PySide6 desktop application for Kali Linux. It provides optional voice input/output, OpenAI-compatible or Ollama AI, webcam vision, MediaPipe hand cursor control, and permission-controlled XFCE desktop automation.

## Requirements

- Kali Linux / Debian with a graphical desktop
- Python 3.11+
- PortAudio for microphone support
- A webcam for vision features
- X11 or XWayland is recommended for desktop automation

## Install

```bash
chmod +x scripts/setup.sh scripts/run.sh scripts/uninstall.sh
./scripts/setup.sh
cp .env.example .env
nano .env
./scripts/run.sh
```

## API configuration

Do not commit API keys. Keep secrets in `.env` or system environment variables.

OpenAI:

```bash
OPENAI_API_KEY=sk-your-key
JARVIS_AI_PROVIDER=openai
JARVIS_AI_MODEL=gpt-4o-mini
JARVIS_AI_BASE_URL=https://api.openai.com/v1
```

Ollama:

```bash
JARVIS_AI_PROVIDER=ollama
JARVIS_AI_MODEL=llama3.2
JARVIS_AI_BASE_URL=http://127.0.0.1:11434
```

LM Studio or an OpenAI-compatible server:

```bash
JARVIS_AI_PROVIDER=lmstudio
JARVIS_AI_MODEL=your-model-name
JARVIS_AI_BASE_URL=http://127.0.0.1:1234/v1
```

## Voice engines

Google Speech Recognition is the default network recognition engine. Offline recognition uses `recognize_whisper` and Whisper dependencies.

```bash
JARVIS_STT_ENGINE=whisper
JARVIS_TTS_ENGINE=pyttsx3
```

Piper TTS:

```bash
JARVIS_TTS_ENGINE=piper
JARVIS_PIPER_VOICE=/absolute/path/to/voice.onnx
```

## Privacy and safety

- Camera frames are not written to disk by default.
- Camera and hand control are disabled by default.
- Hand control has a visible status and stop control.
- Keyboard typing is disabled unless explicitly enabled in Settings.
- Destructive shell operations are not exposed.

## Development tests

```bash
source .venv/bin/activate
python -m unittest discover -s tests -v
python -m jarvis.main
```
