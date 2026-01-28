"""
Production configuration for Speech-to-Speech Translation App
"""

import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).parent.parent
TEMP_DIR = BASE_DIR / "temp"
UI_DIR = BASE_DIR / "ui"

# Create necessary directories
TEMP_DIR.mkdir(exist_ok=True)
UI_DIR.mkdir(exist_ok=True)

# Server configuration
HOST = "0.0.0.0"
PORT = 8000
DEBUG = False

# Audio processing
AUDIO_SAMPLE_RATE = 16000  # Optimal for speech recognition
AUDIO_MIN_DURATION_MS = 100  # Minimum recording duration (allows short phrases)
AUDIO_MAX_DURATION_MS = 300000  # 5 minutes max
SILENCE_THRESHOLD = 25  # Lower = more sensitive
SILENCE_DURATION_MS = 2500  # Stop after 2.5 seconds

# Translation settings
TRANSLATION_MAX_LENGTH = 512
TRANSLATION_TEMPERATURE = 0.7
TRANSLATION_TOP_P = 0.9
TRANSLATION_NUM_BEAMS = 4

# Ollama settings (optional)
OLLAMA_ENABLED = True
OLLAMA_API_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "gemma2:1b"
OLLAMA_TIMEOUT = 5  # seconds

# ASR settings
ASR_MODEL_SIZE = "small.en"
ASR_DEVICE = "cpu"
ASR_LANGUAGE = "en"

# TTS settings
TTS_LANGUAGE = "hi"
TTS_SLOW = False

# Logging
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# API settings
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB
ALLOWED_AUDIO_FORMATS = ["webm", "wav", "mp3", "m4a"]
API_TIMEOUT = 300  # 5 minutes for processing

# CORS settings
CORS_ORIGINS = ["*"]
CORS_METHODS = ["*"]
CORS_HEADERS = ["*"]

# Performance
WORKERS = 4
THREADS_PER_WORKER = 2
