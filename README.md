# 🎤 AI-Powered Voice Classification System

A sophisticated Python application that captures live voice input, transcribes it using offline WhisperX, and classifies announcements using zero-shot classification with DistilBERT.

## ✨ Features

- **🎯 Live Voice Input**: Real-time microphone capture with ambient noise adjustment
- **🧠 High-Accuracy Transcription**: Offline WhisperX model for speech-to-text conversion
- **🔍 Smart Classification**: Zero-shot classification using Hugging Face DistilBERT
- **🏢 Area-Specific Categories**: Predefined category sets for different environments
- **➕ Custom Categories**: Add your own classification categories
- **🚨 Priority Alerting**: High-confidence alerts flagged as "HIGH PRIORITY"
- **🔄 Offline Ready**: Works completely offline after initial model download
- **⚡ CUDA Support**: GPU acceleration when available
- **🛡️ Error Handling**: Comprehensive error handling for all components

## 🏗️ System Architecture

```
Microphone → Speech Recognition → WhisperX → Text → DistilBERT → Classification Result
```

## 📋 Prerequisites

- **Python 3.8+** (Python 3.9+ recommended)
- **Microphone** connected to your system
- **8GB+ RAM** (recommended for optimal performance)
- **NVIDIA GPU** (optional, for CUDA acceleration)

## 🚀 Installation

### 1. Clone or Download the Project

```bash
# If using git
git clone <repository-url>
cd hackquest-pa-system

# Or download the files directly to a folder
```

### 2. Create a Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv voice_classifier_env

# Activate virtual environment
# On Windows:
voice_classifier_env\Scripts\activate
# On macOS/Linux:
source voice_classifier_env/bin/activate
```

### 3. Install Dependencies

#### Option A: Windows Users (Recommended)
```bash
# Use the Windows installation script
python install_windows.py

# Or use the batch file
install.bat
```

#### Option B: Manual Installation
```bash
# For Windows users with compilation issues:
pip install -r requirements_windows.txt

# For other platforms:
pip install -r requirements.txt
```

**Note**: The first installation may take 10-15 minutes as it downloads large ML models.

#### Option C: If You Encounter Compilation Errors
```bash
# Install packages one by one to identify issues
pip install torch torchvision torchaudio
pip install transformers
pip install speechrecognition
pip install pyaudio
pip install whisperx
```

### 4. Verify Installation

```bash
python voice_classifier.py --help
```

## 🎮 Usage

### Basic Usage

```bash
python voice_classifier.py
```

### Step-by-Step Process

1. **Select Area**: Choose from factory, airport, school, train_station, or mall
2. **Add Categories** (optional): Add custom classification categories
3. **Speak**: Clearly announce your message when prompted
4. **Review Results**: View transcription, classification, and confidence score

### Example Session

```
🎯 AI-Powered Voice Classification System
==================================================
🚀 Initializing Voice Classification System...
💻 Device: CUDA

📥 Loading WhisperX model (this may take a while on first run)...
✅ WhisperX model loaded successfully
📥 Loading DistilBERT classification model...
✅ DistilBERT model loaded successfully

🏢 Available areas:
  1. factory
  2. airport
  3. school
  4. train_station
  5. mall

📍 Enter area name: factory
📋 Default categories for factory: ['Safety Alert', 'Maintenance Update', 'Shift Update', 'General Info']

➕ Add custom categories? (y/n): n

🎤 Preparing microphone...
🔧 Adjusting for ambient noise...
🎤 Listening... Please speak your announcement clearly.
✅ Audio captured successfully
🔄 Transcribing audio...
✅ Transcription successful

📝 Transcribed Text: Emergency shutdown required in section B

🧠 Classifying text...

==================================================
📊 CLASSIFICATION RESULTS
==================================================
📝 Original Text     : Emergency shutdown required in section B
🎯 Predicted Category: Safety Alert
📈 Confidence Score  : 0.92
⚡ Alert Level       : 🚨 HIGH PRIORITY
==================================================
```

## 🏢 Supported Areas & Categories

| Area | Default Categories |
|------|-------------------|
| **Factory** | Safety Alert, Maintenance Update, Shift Update, General Info |
| **Airport** | Flight Update, Security Alert, Emergency, General Info |
| **School** | Emergency, Class Update, Event Info, General Announcement |
| **Train Station** | Train Update, Emergency, Security Alert, General Info |
| **Mall** | Emergency, Promotional / Event Info, Security Alert, General Info |

## ⚙️ Configuration

### High-Confidence Threshold

The system flags classifications with confidence ≥ 0.85 as "HIGH PRIORITY". You can modify this in the code:

```python
HIGH_CONFIDENCE_THRESHOLD = 0.85  # Adjust as needed
```

### Model Selection

The system uses:
- **WhisperX**: `large-v2` model for transcription
- **DistilBERT**: `typeform/distilbert-base-uncased-mnli` for classification

## 🔧 Troubleshooting

### Common Issues

#### 1. Microphone Not Working
```
❌ Microphone error: [Errno -9996] Invalid input device
```
**Solution**: Check microphone permissions and ensure it's the default input device.

#### 2. CUDA Out of Memory
```
❌ Error loading models: CUDA out of memory
```
**Solution**: The system will automatically fall back to CPU mode. Close other GPU-intensive applications.

#### 3. Model Download Fails
```
❌ Error loading models: Connection error
```
**Solution**: Ensure stable internet connection for initial model download. Models are cached locally after first download.

#### 4. Audio Recognition Issues
```
❌ Could not understand audio. Please try again.
```
**Solutions**:
- Speak clearly and closer to the microphone
- Reduce background noise
- Check microphone quality
- Ensure proper audio levels

### Performance Optimization

#### For Better Performance:
1. **Use GPU**: Ensure CUDA-compatible GPU and drivers installed
2. **Close Background Apps**: Free up RAM and CPU resources
3. **Good Microphone**: Use a quality microphone for better audio capture
4. **Quiet Environment**: Minimize background noise

#### For Lower Resource Usage:
1. **CPU Mode**: The system automatically uses CPU if GPU unavailable
2. **Smaller Models**: Modify the WhisperX model size (requires code changes)

## 📁 Project Structure

```
hackquest-pa-system/
├── voice_classifier.py    # Main application script
├── requirements.txt       # Python dependencies
├── README.md             # This documentation
└── temp_audio.wav        # Temporary file (auto-created/deleted)
```

## 🔒 Privacy & Security

- **Offline Operation**: All processing happens locally after initial model download
- **No Data Transmission**: Your voice data never leaves your machine
- **Temporary Files**: Audio files are automatically deleted after processing
- **Local Models**: All AI models run on your hardware

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source. Please check the license file for details.

## 🆘 Support

If you encounter issues:

1. Check the troubleshooting section above
2. Verify all dependencies are correctly installed
3. Ensure your Python version is 3.8+
4. Check microphone permissions and hardware
5. Review error messages for specific guidance

## 🎯 Use Cases

This system is perfect for:

- **Industrial Settings**: Factory safety announcements and maintenance updates
- **Transportation**: Airport and train station announcements
- **Education**: School emergency and event announcements
- **Retail**: Mall promotional and security announcements
- **Custom Applications**: Any scenario requiring voice-based announcement classification

---

**Happy Voice Classifying! 🎤✨**
