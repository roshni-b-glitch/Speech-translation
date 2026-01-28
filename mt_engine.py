from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch

MODEL_NAME = "facebook/nllb-200-distilled-600M"

# Load NLLB model for translation
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
model.to("cpu")

# Language codes for NLLB (must match tokenizer's language codes)
LANG_CODES = {
    "en": "eng_Latn",  # English
    "hi": "hin_Deva",  # Hindi (Devanagari script)
}

def translate_en_to_hi(text: str) -> str:
    """
    Translate English to Hindi using NLLB-200 model
    Uses the simple pipeline approach which is more reliable
    """
    try:
        if not text or not text.strip():
            return ""
        
        # Set source language
        tokenizer.src_lang = LANG_CODES["en"]
        
        # Encode input
        encoded = tokenizer(text, return_tensors="pt")
        
        # Generate translation with Hindi as target
        # The model will generate Hindi text based on the input
        generated_tokens = model.generate(
            **encoded,
            forced_bos_token_id=tokenizer.convert_tokens_to_ids(LANG_CODES["hi"]),
            max_length=128
        )
        
        # Decode to get translation
        translation = tokenizer.decode(generated_tokens[0], skip_special_tokens=True)
        
        if translation and translation.strip():
            print(f"✓ Translation: '{text}' → '{translation}'")
            return translation.strip()
        else:
            print(f"⚠ Translation returned empty for: '{text}'")
            return ""
        
    except Exception as e:
        print(f"✗ Translation error: {e}")
        import traceback
        traceback.print_exc()
        return ""

def translate_with_context(text: str) -> str:
    """
    Direct translation using NLLB model
    Ollama is optional enhancement
    Handles even single words and short phrases
    """
    if not text:
        return ""
    
    # Get NLLB translation (even for single words)
    translation = translate_en_to_hi(text)
    
    # Optional: Enhance with Ollama (non-blocking)
    try:
        import requests
        import threading
        
        def enhance_translation():
            try:
                prompt = f"Hindi translation of '{text}' is '{translation}'. Correct if needed, keep brief."
                response = requests.post(
                    "http://localhost:11434/api/generate",
                    json={
                        "model": "gemma2:1b",
                        "prompt": prompt,
                        "stream": False
                    },
                    timeout=5
                )
                if response.status_code == 200:
                    result = response.json().get("response", "").strip()
                    if result and len(result) < 200:
                        return result
            except:
                pass
            return translation
        
        # Try Ollama enhancement in background (don't block)
        try:
            enhanced = enhance_translation()
            if enhanced != translation:
                return enhanced
        except:
            pass
    except:
        pass
    
    return translation

print("[OK] MT Engine Loaded Successfully (NLLB-200).") 
