# Setup Guide for Enhanced Speech Translator

## System Requirements

Your application now uses:
- **Translation Model**: facebook/nllb-200-distilled-600M (better quality multilingual translation)
- **Context Awareness**: Ollama with gemma2:1b LLM (for natural, context-aware responses)

## Installation Steps

### 1. Install Ollama
Download and install Ollama from: https://ollama.ai

### 2. Pull the Gemma2 Model
Open a terminal and run:
```bash
ollama pull gemma2:1b
```

### 3. Start Ollama Service
Run Ollama in a separate terminal (it will run on localhost:11434 by default):
```bash
ollama serve
```

### 4. Verify Installation
The server will automatically try to connect to Ollama at http://localhost:11434

## How It Works

### Architecture Flow:
```
Audio Input
    ↓
Whisper (ASR) → English Transcription
    ↓
NLLB Model → Initial Hindi Translation
    ↓
Ollama LLM (gemma2:1b) → Context-Aware Enhancement
    ↓
gTTS → Hindi Speech Output
```

## Features

✅ **Real-time Speech Recognition** - English audio to text
✅ **Advanced Translation** - NLLB-200 model (better than Marian)
✅ **Context-Aware Responses** - Ollama LLM improves translations
✅ **Natural Speech Output** - gTTS for Hindi audio
✅ **Interactive UI** - Visual waveform, real-time status updates

## Troubleshooting

### Ollama Connection Error
If you see "Ollama error: Connection refused", make sure:
1. Ollama is installed: https://ollama.ai
2. Run `ollama serve` in a separate terminal
3. Gemma2 model is pulled: `ollama pull gemma2:1b`

### Model Download Issues
The NLLB model is large (~1.2GB). First run may take time.

### Performance Tips
- For faster responses on CPU, the app uses gemma2:1b (light model)
- gTTS uses internet connection for TTS generation
- WebRTC audio capture requires HTTPS in production

## API Endpoint

**POST** `/process`
- Input: Audio file (WebM format)
- Output: JSON with transcription, translation, and audio URL

Example Response:
```json
{
  "transcription": "Hello, how are you?",
  "translation": "नमस्ते, आप कैसे हैं?",
  "tts_audio": "/temp/tts.mp3"
}
```

## Notes

- Ollama fallback: If Ollama is unavailable, direct NLLB translation is used
- The context-aware LLM enhances translation naturalness
- First request takes longer (model initialization)
- Subsequent requests are faster
