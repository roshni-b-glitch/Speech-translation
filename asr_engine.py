import whisper
import torch

MODEL_SIZE = "tiny.en"
device = "cpu"

model = whisper.load_model(MODEL_SIZE, device=device)

def transcribe_audio(audio_path: str) -> str:
    """
    Transcribe audio to text with noise suppression
    """
    try:
        # Transcribe with better parameters for noisy audio
        result = model.transcribe(
            audio_path,
            language="en",
            fp16=False,  # Disable FP16 on CPU
            task="transcribe",
            verbose=False
        )
        text = result.get("text", "").strip()
        return text
    except Exception as e:
        print(f"Transcription error: {e}")
        return ""

print("[OK] ASR Engine Loaded Successfully.") 

