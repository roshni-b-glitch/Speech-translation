from gtts import gTTS
import os

def generate_tts(text: str) -> str:
    """
    Generate Hindi speech from text
    """
    try:
        os.makedirs("temp", exist_ok=True)
        path = "temp/tts.mp3"
        
        # Generate TTS with Hindi language
        tts = gTTS(text=text, lang="hi", slow=False)
        tts.save(path)
        return path
    except Exception as e:
        print(f"TTS Error: {e}")
        return ""

print("[OK] TTS Engine Loaded Successfully.")
