# Speech to Speech Translation App - Ready to Use

## System Status: ✓ LIVE

**Server Running:** http://localhost:8000
**Port:** 8000

---

## Features Implemented

### 1. **Real-Time Speech Recognition (ASR)**
- Using OpenAI Whisper (small.en model)
- Auto-detects English speech
- Runs on CPU efficiently

### 2. **Advanced Translation (NLLB-200)**
- Replaces older Helsinki-NLP model
- Better multilingual support
- More accurate translations

### 3. **Context-Aware Translation (Ollama)**
- Integrates Gemma2:1b LLM
- Improves translation naturalness
- Falls back gracefully if Ollama unavailable

### 4. **Text-to-Speech (gTTS)**
- Generates Hindi audio output
- Natural pronunciation
- Streaming support

### 5. **Noise Reduction & Audio Enhancement**
- Silence detection and trimming
- Volume normalization
- Dynamic range compression
- Background noise reduction via silence splitting

### 6. **Interactive Web UI**
- Real-time waveform visualization
- Audio silence detection
- Auto-stop on 2 seconds of silence
- Status indicators (recording, processing, complete)
- Clean, responsive design
- Error handling and user feedback

---

## How to Use

1. **Open the app:** http://localhost:8000
2. **Click "Start Recording"** - Microphone indicator shows recording status
3. **Speak in English** - Waveform displays in real-time
4. **Stop recording** manually or app auto-stops after 2 seconds of silence
5. **View results:**
   - English transcription
   - Hindi translation
   - Hindi audio playback

---

## Components

### Backend (Python)
- `app/main.py` - FastAPI server with audio processing
- `app/asr_engine.py` - Whisper speech recognition
- `app/mt_engine.py` - NLLB + Ollama translation
- `app/tts_engine.py` - gTTS Hindi speech synthesis

### Frontend (JavaScript/HTML/CSS)
- `ui/index.html` - Modern responsive UI
- `ui/script.js` - Audio recording with silence detection & visualization
- `ui/styles.css` - Beautiful gradient design

---

## Audio Enhancements

The app automatically:
1. **Detects silence** - Stops recording after 2 seconds of quiet
2. **Trims silence** - Removes leading/trailing quiet parts
3. **Normalizes volume** - Equalizes loud/quiet sections
4. **Compresses dynamic range** - Makes quiet speech audible
5. **Prevents clipping** - Avoids distortion from over-amplification

---

## Optional: Ollama Integration

For better context-aware translations, install Ollama:

```bash
# Download from: https://ollama.ai
ollama serve          # In separate terminal
ollama pull gemma2:1b # Pull the model
```

Without Ollama, the app uses direct NLLB translation (still works great!).

---

## API Endpoint

**POST** `/process`
- Accepts: Audio file (WebM format)
- Returns: JSON with transcription, translation, TTS audio URL

```json
{
  "transcription": "Hello, how are you?",
  "translation": "नमस्ते, आप कैसे हैं?",
  "tts_audio": "/temp/tts.mp3"
}
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| 404 on /styles.css, /script.js | Server restarted, all working now |
| No audio captured | Check microphone permissions, speak clearly |
| Background noise | App filters silence, speak within 2 seconds |
| Ollama connection error | Install Ollama or app uses fallback NLLB |
| Encoding errors (emoji) | Fixed - using text instead of unicode |

---

## Next Steps

1. **Test the app:** Record some English speech
2. **Check translations:** Verify Hindi quality
3. **Optional:** Install Ollama for enhanced context awareness
4. **Deploy:** Use production server (Gunicorn, etc.)

Enjoy your speech translator! 🎤 → 🇮🇳
