from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import os
import sys
import logging
from pathlib import Path
import wave
import struct
import math

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import (
    CORS_ORIGINS, CORS_METHODS, CORS_HEADERS, LOG_LEVEL,
    TRANSLATION_MAX_LENGTH, AUDIO_SAMPLE_RATE
)
from app.asr_engine import transcribe_audio
from app.mt_engine import translate_with_context 
from app.tts_engine import generate_tts

# Setup logging
logging.basicConfig(level=LOG_LEVEL)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Speech-to-Speech Translator",
    description="Real-time English to Hindi speech translation",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=CORS_METHODS,
    allow_headers=CORS_HEADERS,
)

# Mount temp directory for audio files
app.mount("/temp", StaticFiles(directory="temp"), name="temp")

def enhance_audio(audio_path: str) -> str:
    """
    Enhance audio quality: reduce noise, normalize volume, and trim silence
    Uses scipy and soundfile instead of pydub (no ffmpeg needed)
    1. Remove silence at start and end
    2. Normalize audio volume
    """
    try:
        import soundfile as sf
        import numpy as np
        from scipy import signal
        
        # Load audio
        audio, sr = sf.read(audio_path)
        
        if len(audio) == 0:
            logger.warning("Empty audio file")
            return audio_path
        
        # Convert to mono if stereo
        if len(audio.shape) > 1:
            audio = np.mean(audio, axis=1)
        
        # 1. Remove silence at start and end
        # Calculate RMS energy
        frame_length = int(sr * 0.02)  # 20ms frames
        hop_length = frame_length // 2
        
        energy = np.array([
            np.sqrt(np.sum(audio[i:i+frame_length]**2))
            for i in range(0, len(audio), hop_length)
        ])
        
        # Threshold for silence
        threshold = np.max(energy) * 0.02
        
        # Find non-silent frames
        non_silent = np.where(energy > threshold)[0]
        if len(non_silent) > 0:
            start_frame = non_silent[0]
            end_frame = non_silent[-1]
            start_sample = max(0, start_frame * hop_length)
            end_sample = min(len(audio), (end_frame + 1) * hop_length)
            audio = audio[start_sample:end_sample]
        
        # 2. Normalize audio volume
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            audio = audio / max_val * 0.95  # Leave 5% headroom
        
        # 3. Export enhanced audio
        enhanced_path = audio_path.replace('.wav', '_enhanced.wav')
        sf.write(enhanced_path, audio, sr)
        
        logger.info(f"Audio enhanced: {audio_path} -> {enhanced_path}")
        return enhanced_path
        
    except Exception as e:
        logger.error(f"Audio enhancement failed: {e}, using original")
        return audio_path

@app.post("/process")
async def process_audio(file: UploadFile = File(...)):
    """
    Process audio file: transcribe, translate, and generate speech
    Production-ready endpoint with comprehensive error handling
    """
    audio_path = None
    wav_path = None
    
    try:
        # Validate file
        if not file.filename:
            return JSONResponse({"error": "No file provided"}, status_code=400)
        
        # Create temp directory
        os.makedirs("temp", exist_ok=True)
        
        # Save uploaded file
        audio_path = f"temp/{file.filename}"
        try:
            with open(audio_path, "wb") as f:
                content = await file.read()
                if not content:
                    return JSONResponse(
                        {"error": "No audio data received"},
                        status_code=400
                    )
                f.write(content)
            logger.info(f"Audio file saved: {audio_path}")
        except Exception as e:
            logger.error(f"Failed to save audio file: {e}")
            return JSONResponse(
                {"error": f"Failed to save audio: {str(e)}"},
                status_code=500
            )
        
        # Convert to WAV if needed
        wav_path = "temp/record.wav"
        try:
            file_ext = audio_path.split('.')[-1].lower()
            
            # If already WAV, use directly; otherwise convert
            if file_ext == 'wav':
                wav_path = audio_path
                logger.info(f"Audio is WAV format, using directly: {wav_path}")
            else:
                # For webm and other formats, use ffmpeg if available, otherwise try simple conversion
                try:
                    import subprocess
                    result = subprocess.run(
                        ["ffmpeg", "-i", audio_path, "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1", wav_path, "-y"],
                        capture_output=True,
                        timeout=30
                    )
                    if result.returncode != 0:
                        raise Exception("FFmpeg conversion failed")
                    logger.info(f"Audio converted to WAV via FFmpeg: {wav_path}")
                except (FileNotFoundError, Exception) as ffmpeg_error:
                    # FFmpeg not available, try direct audio reading if possible
                    logger.warning(f"FFmpeg not available or failed: {ffmpeg_error}. Attempting alternative conversion...")
                    try:
                        import soundfile as sf
                        import librosa
                        # Load with librosa (supports webm on some systems)
                        y, sr = librosa.load(audio_path, sr=16000, mono=True)
                        sf.write(wav_path, y, sr)
                        logger.info(f"Audio converted to WAV via librosa: {wav_path}")
                    except Exception as lib_error:
                        logger.error(f"Both FFmpeg and librosa conversion failed: {lib_error}")
                        return JSONResponse(
                            {"error": f"Audio format not supported. Please use WAV format. Error: {str(lib_error)}"},
                            status_code=400
                        )
            
            if not os.path.exists(wav_path):
                raise Exception("WAV file was not created")
                
        except Exception as e:
            logger.error(f"Failed to convert audio: {e}")
            return JSONResponse(
                {"error": f"Failed to process audio format: {str(e)}"},
                status_code=400
            )
        
        # Enhance audio quality
        enhanced_wav_path = enhance_audio(wav_path)
        
        # ASR - Speech to Text (English)
        try:
            text = transcribe_audio(enhanced_wav_path)
            # Accept even single words - don't reject on length
            if text is None:
                text = ""
            logger.info(f"Transcribed text: {text[:100] if text else '(empty)'}...")
        except Exception as e:
            logger.error(f"ASR failed: {e}")
            return JSONResponse(
                {"error": f"Speech recognition failed: {str(e)}"},
                status_code=500
            )
        
        # Translation - English to Hindi
        try:
            # Even if text is empty, try to translate (may still produce output from whisper noise)
            translated_text = translate_with_context(text) if text else ""
            # Log what we got
            logger.info(f"Translation result: input='{text[:50]}...' output='{translated_text[:50] if translated_text else '(empty)'}...'")
            # Don't fallback to English - keep translation result even if empty
            # Only fallback if translation itself errored out
            logger.info(f"Translated text: {translated_text[:100] if translated_text else '(no translation)'}...")
        except Exception as e:
            logger.error(f"Translation failed: {e}")
            translated_text = ""  # Don't fallback to English, keep it empty
        
        # TTS - Hindi Text to Speech (only if we have text to speak)
        tts_path = None
        if translated_text and translated_text.strip():
            try:
                tts_path = generate_tts(translated_text)
                if not tts_path or not os.path.exists(tts_path):
                    logger.warning("TTS file not generated for translated text")
                    tts_path = None
                else:
                    logger.info(f"TTS generated: {tts_path}")
            except Exception as e:
                logger.error(f"TTS failed: {e}")
                tts_path = None
        
        # Success response (return what we have, even if some parts are empty)
        response_data = {
            "transcription": text.strip() if text else "",
            "translation": translated_text.strip() if translated_text else "",
            "tts_audio": f"/temp/{os.path.basename(tts_path)}" if tts_path else None
        }
        
        logger.info(f"Processing complete: {response_data}")
        return JSONResponse(response_data)

    except Exception as e:
        logger.exception(f"Unexpected error in process_audio: {e}")
        return JSONResponse(
            {"error": f"Internal server error: {str(e)}"},
            status_code=500
        )
    
    finally:
        # Cleanup temporary files
        try:
            if audio_path and os.path.exists(audio_path):
                os.remove(audio_path)
                logger.debug(f"Cleaned up: {audio_path}")
        except:
            pass

@app.get("/")
def serve_index():
    """Serve index.html"""
    try:
        with open("ui/index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(f.read())
    except Exception as e:
        logger.error(f"Failed to serve index: {e}")
        return HTMLResponse("<h1>Welcome to Speech Translator</h1>")

@app.get("/{file_path:path}")
def serve_static(file_path: str):
    """Serve static files (CSS, JS)"""
    try:
        file_map = {
            "styles.css": ("ui/styles.css", "text/css"),
            "script.js": ("ui/script.js", "application/javascript"),
        }
        if file_path in file_map:
            path, media_type = file_map[file_path]
            with open(path, "r", encoding="utf-8") as f:
                return HTMLResponse(f.read(), media_type=media_type)
    except Exception as e:
        logger.debug(f"Static file not found: {file_path}")
    
    return JSONResponse({"error": "Not found"}, status_code=404)

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return JSONResponse({
        "status": "healthy",
        "service": "Speech-to-Speech Translator",
        "version": "1.0.0"
    })

@app.get("/test-translation/{text}")
def test_translation(text: str):
    """Test translation endpoint for debugging"""
    try:
        from app.mt_engine import translate_en_to_hi
        result = translate_en_to_hi(text)
        return JSONResponse({
            "input": text,
            "output": result,
            "success": bool(result)
        })
    except Exception as e:
        logger.error(f"Test translation failed: {e}")
        return JSONResponse({
            "error": str(e),
            "input": text
        }, status_code=500)

logger.info("[OK] FastAPI app started successfully")
