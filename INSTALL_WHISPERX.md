# Installing WhisperX on Windows

WhisperX has compilation issues on Windows with Python 3.13. Here are several solutions:

## Option 1: Use Pre-compiled Wheel (Recommended)

```bash
# Try installing from a pre-compiled wheel
pip install --only-binary=whisperx whisperx

# If that fails, try with no dependencies
pip install --no-deps whisperx
```

## Option 2: Install Dependencies Separately

```bash
# Install WhisperX dependencies first
pip install torch torchaudio
pip install transformers
pip install librosa
pip install soundfile
pip install ffmpeg-python

# Then try WhisperX
pip install whisperx
```

## Option 3: Use Alternative Speech-to-Text

If WhisperX continues to fail, you can modify the code to use an alternative:

### Option 3a: Use OpenAI Whisper (simpler)
```bash
pip install openai-whisper
```

### Option 3b: Use SpeechRecognition with Google
The speech_recognition library already supports Google's speech-to-text API.

## Option 4: Use Conda (Alternative Python Environment)

```bash
# Install Anaconda/Miniconda first
conda install -c conda-forge whisperx
```

## Option 5: Docker (Advanced)

```bash
# Run in Docker container
docker run -it --rm -v %cd%:/app python:3.11 bash
cd /app
pip install -r requirements.txt
pip install whisperx
```

## Testing WhisperX Installation

After installing, test with:

```python
try:
    import whisperx
    print("✅ WhisperX installed successfully")
except ImportError as e:
    print(f"❌ WhisperX import failed: {e}")
```

## Fallback Solution

If WhisperX cannot be installed, the voice classifier can be modified to use alternative speech-to-text methods. Contact the developer for a fallback version.

